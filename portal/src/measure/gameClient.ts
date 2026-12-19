// A minimal game client for the PC test server (deploy/testserver.sh): it logs a character in and keeps it on its map,
// so test-only scripts there can make it attack (deploy/testserver/npc/measure.txt). It reads only the login and
// character-select replies; everything the map server sends is discarded, since the scripts report what they measure
// through the database. Packet layouts are the 2026-02-19 client's (tools/docker/docker-compose.yml's PACKETVER):
// no obfuscation or shuffled IDs after 2018-03-07.

import net from "node:net";

export type Login = { host: string; loginPort: number; user: string; password: string; slot: number };

/** A connected character; close() logs it out. */
export type Session = { accountId: number; charId: number; close: () => void };

class Connection {
  private buffer = Buffer.alloc(0);
  private waiters: Array<() => void> = [];
  private closed = false;
  readonly socket: net.Socket;

  constructor(host: string, port: number) {
    this.socket = net.connect({ host, port });
    this.socket.on("data", (chunk) => {
      this.buffer = Buffer.concat([this.buffer, chunk]);
      this.wake();
    });
    this.socket.on("close", () => {
      this.closed = true;
      this.wake();
    });
    this.socket.on("error", () => {});
  }

  private wake(): void {
    for (const waiter of this.waiters.splice(0)) waiter();
  }

  send(packet: Buffer): void {
    this.socket.write(packet);
  }

  /** Waits for n bytes and takes them off the front of what has arrived. */
  async read(n: number, timeoutMs = 10_000): Promise<Buffer> {
    const deadline = Date.now() + timeoutMs;
    while (this.buffer.length < n) {
      if (this.closed) throw new Error("The server closed the connection");
      const left = deadline - Date.now();
      if (left <= 0) throw new Error(`Timed out waiting for ${n} bytes`);
      await new Promise<void>((resolve) => {
        const timer = setTimeout(resolve, left);
        this.waiters.push(() => {
          clearTimeout(timer);
          resolve();
        });
      });
    }
    const out = this.buffer.subarray(0, n);
    this.buffer = this.buffer.subarray(n);
    return out;
  }

  /** Throws away whatever has arrived and keeps throwing away what arrives later. */
  discard(): void {
    this.buffer = Buffer.alloc(0);
    this.socket.removeAllListeners("data");
    this.socket.on("data", () => {});
  }

  close(): void {
    this.socket.destroy();
  }
}

function fixedString(text: string, length: number): Buffer {
  const out = Buffer.alloc(length);
  out.write(text, "latin1");
  return out;
}

function ipv4(value: number): string {
  return [value & 255, (value >> 8) & 255, (value >> 16) & 255, (value >>> 24) & 255].join(".");
}

const AC_ACCEPT_LOGIN = 0x0ac4;
const AC_REFUSE_LOGIN = 0x083e;
const HC_NOTIFY_ZONESVR = 0x0ac5;
const HC_REFUSE_ENTER = 0x006c;

/** Logs the character in the given slot in and leaves it standing on its map until close(). */
export async function connect(login: Login): Promise<Session> {
  const loginServer = new Connection(login.host, login.loginPort);
  const request = Buffer.concat([
    Buffer.from([0x64, 0x00]),
    Buffer.alloc(4),
    fixedString(login.user, 24),
    fixedString(login.password, 24),
    Buffer.from([0]),
  ]);
  loginServer.send(request);
  const head = await loginServer.read(2);
  const replyId = head.readUInt16LE(0);
  if (replyId === AC_REFUSE_LOGIN) throw new Error(`The login server refused ${login.user}`);
  if (replyId !== AC_ACCEPT_LOGIN) throw new Error(`Unexpected login reply 0x${replyId.toString(16)}`);
  const length = (await loginServer.read(2)).readUInt16LE(0);
  const accept = await loginServer.read(length - 4);
  loginServer.close();
  // Offsets from the start of the packet: login_id1 4, AID 8, login_id2 12, sex 46, the first char server at 64.
  const loginId1 = accept.readUInt32LE(0);
  const accountId = accept.readUInt32LE(4);
  const loginId2 = accept.readUInt32LE(8);
  const sex = accept.readUInt8(42);
  const charIp = ipv4(accept.readUInt32LE(60));
  const charPort = accept.readUInt16LE(64);

  const charServer = new Connection(charIp === "0.0.0.0" ? login.host : charIp, charPort);
  const enter = Buffer.alloc(17);
  enter.writeUInt16LE(0x65, 0);
  enter.writeUInt32LE(accountId, 2);
  enter.writeUInt32LE(loginId1, 6);
  enter.writeUInt32LE(loginId2, 10);
  enter.writeUInt8(sex, 16);
  charServer.send(enter);
  await charServer.read(4); // the account ID, sent bare
  // Let the character list arrive, then drop it: the slot is known.
  await new Promise((resolve) => setTimeout(resolve, 1000));
  charServer.discard();
  const zone = await new Promise<Buffer>((resolve, reject) => {
    let pending = Buffer.alloc(0);
    charServer.socket.removeAllListeners("data");
    charServer.socket.on("data", (chunk) => {
      pending = Buffer.concat([pending, chunk]);
      if (pending.length >= 2 && pending.readUInt16LE(0) === HC_REFUSE_ENTER) {
        reject(new Error(`The char server refused slot ${login.slot}`));
      } else if (pending.length >= 156 && pending.readUInt16LE(0) === HC_NOTIFY_ZONESVR) {
        resolve(pending.subarray(0, 156));
      }
    });
    setTimeout(() => reject(new Error("Timed out selecting the character")), 10_000);
    charServer.send(Buffer.from([0x66, 0x00, login.slot]));
  });
  charServer.close();
  const charId = zone.readUInt32LE(2);
  const mapIp = ipv4(zone.readUInt32LE(22));
  const mapPort = zone.readUInt16LE(26);

  const mapServer = new Connection(mapIp === "0.0.0.0" ? login.host : mapIp, mapPort);
  const want = Buffer.alloc(23);
  want.writeUInt16LE(0x0436, 0);
  want.writeUInt32LE(accountId, 2);
  want.writeUInt32LE(charId, 6);
  want.writeUInt32LE(loginId1, 10);
  want.writeUInt32LE(Date.now() >>> 0, 14);
  want.writeUInt8(sex, 22);
  mapServer.send(want);
  await mapServer.read(4); // the account ID, sent bare once the map server accepts the connection
  mapServer.discard();
  // The map server sends the map, then waits for the client to say it has loaded it.
  await new Promise((resolve) => setTimeout(resolve, 1500));
  mapServer.send(Buffer.from([0x7d, 0x00]));
  // A connection that sends nothing is dropped after a minute, so tell it the time now and then.
  const keepAlive = setInterval(() => {
    const tick = Buffer.alloc(6);
    tick.writeUInt16LE(0x0360, 0);
    tick.writeUInt32LE(Date.now() >>> 0, 2);
    mapServer.send(tick);
  }, 10_000);
  return {
    accountId,
    charId,
    close: () => {
      clearInterval(keepAlive);
      mapServer.close();
    },
  };
}
