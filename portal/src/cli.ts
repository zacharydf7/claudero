// Maintenance commands, run inside the portal container (deploy/board.sh wraps them over SSH).
import { text } from "node:stream/consumers";
import { generatePassword, md5Hex } from "./auth.ts";
import { formatDigest, formatIssue } from "./digest.ts";
import { isStatus, parseNewIssue, STATUSES } from "./issues.ts";
import { dbConfigFromEnv, MariaDbStore } from "./mariadb.ts";

const USAGE = `Usage:
  help                           this list
  board                          every active item in full, then closed titles (Markdown)
  show <id>                      one item with its history
  image <id>                     an image's bytes, to redirect to a file
  new <bug|feature> <title>      file an item, with its description read from stdin
  comment <id> [--status <s>]    add a comment read from stdin, optionally moving the item
  status <id> <s>                move an item without a comment
  account list
  account create <userid> <M|F> [--gm]   prints the generated password
  account reset-password <userid>        prints the new password

Statuses: ${STATUSES.join(", ")}`;

// The name shown on items, comments and status changes made from here.
const CLI_AUTHOR = { accountId: null, name: process.env.CLI_AUTHOR || "Claude" };

class UsageError extends Error {}

function parseId(value: string | undefined): number {
  const id = Number(value);
  if (!Number.isInteger(id) || id <= 0) throw new UsageError(`Not an id: ${value}`);
  return id;
}

function parseStatus(value: string | undefined) {
  if (!isStatus(value)) throw new UsageError(`Not a status: ${value}`);
  return value;
}

async function run(store: MariaDbStore, args: string[]): Promise<void> {
  const [command, ...rest] = args;
  switch (command) {
    case "board": {
      const issues = await store.listIssues();
      const items = await Promise.all(issues.map((issue) => store.getIssue(issue.id)));
      process.stdout.write(formatDigest(items.filter((item) => item !== null), new Date()));
      return;
    }
    case "show": {
      const item = await store.getIssue(parseId(rest[0]));
      if (!item) throw new UsageError(`No item #${rest[0]}`);
      process.stdout.write(formatIssue(item) + "\n");
      return;
    }
    case "image": {
      const image = await store.getImage(parseId(rest[0]));
      if (!image) throw new UsageError(`No image ${rest[0]}`);
      process.stdout.write(image.data);
      return;
    }
    case "new": {
      const [kind, ...title] = rest;
      const parsed = parseNewIssue({ kind, title: title.join(" "), body: await text(process.stdin) });
      if ("error" in parsed) throw new UsageError(parsed.error);
      const id = await store.createIssue(parsed.kind, parsed.title, parsed.body, CLI_AUTHOR, []);
      console.log(`Created #${id}`);
      return;
    }
    case "comment": {
      const id = parseId(rest[0]);
      const statusFlag = rest.indexOf("--status");
      const status = statusFlag >= 0 ? parseStatus(rest[statusFlag + 1]) : null;
      const body = (await text(process.stdin)).trim();
      if (!body && !status) throw new UsageError("Pipe the comment on stdin, or pass --status.");
      await store.addComment(id, CLI_AUTHOR, body, status, []);
      console.log(`Updated #${id}`);
      return;
    }
    case "status": {
      const id = parseId(rest[0]);
      await store.addComment(id, CLI_AUTHOR, "", parseStatus(rest[1]), []);
      console.log(`Moved #${id} to ${rest[1]}`);
      return;
    }
    case "account":
      return runAccount(store, rest);
    case "help":
      console.log(USAGE);
      return;
    default:
      throw new UsageError(command ? `Unknown command: ${command}` : "No command given.");
  }
}

async function runAccount(store: MariaDbStore, [command, userid, ...rest]: string[]): Promise<void> {
  switch (command) {
    case "list":
      for (const account of await store.listPlayerAccounts()) {
        const flags = [account.groupId >= 99 ? "GM" : "", account.state !== 0 ? "blocked" : ""].filter(Boolean);
        console.log(`${account.accountId}\t${account.userid}\t${account.sex}${flags.length ? `\t${flags.join(", ")}` : ""}`);
      }
      return;
    case "create": {
      const sex = rest[0]?.toUpperCase();
      if (!userid || !/^[A-Za-z0-9_]{4,23}$/.test(userid)) {
        throw new UsageError("Use 4-23 letters, digits or underscores for the userid.");
      }
      if (sex !== "M" && sex !== "F") throw new UsageError("Give the sex as M or F (the game uses it for sprites).");
      if (await store.findAccountByUserid(userid)) throw new UsageError(`${userid} already exists.`);
      const password = generatePassword();
      const accountId = await store.createAccount(userid, md5Hex(password), sex, rest.includes("--gm") ? 99 : 0);
      console.log(`Created ${userid} (account ${accountId}). Password: ${password}`);
      return;
    }
    case "reset-password": {
      const account = userid ? await store.findAccountByUserid(userid) : null;
      if (!account) throw new UsageError(`No account ${userid}`);
      const password = generatePassword();
      await store.setPasswordHash(account.accountId, md5Hex(password));
      console.log(`New password for ${account.userid}: ${password}`);
      return;
    }
    default:
      throw new UsageError(command ? `Unknown account command: ${command}` : "No account command given.");
  }
}

const store = new MariaDbStore(dbConfigFromEnv(process.env));
try {
  await store.migrate();
  await run(store, process.argv.slice(2));
} catch (error) {
  if (!(error instanceof UsageError)) throw error;
  console.error(`${error.message}\n\n${USAGE}`);
  process.exitCode = 1;
} finally {
  await store.close();
}
