// Runs the part of an item script that gives bonuses: bonus to bonus5 statements, if and else, local variables and
// the read-only functions item scripts use (getrefine, readparam, getskilllv and the like). Anything it can't know
// outside the game (a random roll, another player, a function defined in an NPC script) makes the value unknown, and
// a bonus with an unknown value, or under an unknown condition, is reported as unscored rather than guessed.

export type Value = number | string;

/** What a script can read about the character wearing the item. */
export type ScriptContext = {
  refine: number;
  baseLevel: number;
  jobLevel: number;
  jobId: number;
  /** Base stats before bonuses, by readparam name: bStr, bAgi, ... */
  params: Record<string, number>;
  skills: Record<string, number>;
  /** Refine level of the item in each EQI_ slot, for getequiprefinerycnt. */
  equipRefines: Record<string, number>;
  /** Item ID in each EQI_ slot, for getequipid. */
  equipIds: Record<string, number>;
  /** The worn items' IDs, each copy as the item it was made from, for isequipped. */
  wornIds: number[];
  /** The random option's value, for getrandomoptinfo(ROA_OPTVAL). */
  optionValue?: number;
  /** The weapon level of the right hand weapon, for getequipweaponlv. */
  weaponLevel?: number;
  jobIds: Record<string, number>;
  /** The character's job as eaclass(), BaseJob and BaseClass read it, and the EAJ_ constants they're checked with. */
  eaclass?: number;
  baseJob?: number;
  baseClass?: number;
  constants?: Record<string, number>;
  /** The account's rank for a unique or set piece, by its ID, for wornrank. */
  rankOf?: (id: number) => number;
};

/** One bonus statement that ran: bonus2 bAddRace,RC_All,5 is { command: 2, name: "bAddRace", args: ["RC_All", 5] }.
 * `scale` is the percentage of it that counts when the script says so itself, instead of the item's refine and rank: a
 * refinescale's, or 0 after a norefinescale, for as it is. */
export type BonusCall = { command: number; name: string; args: Value[]; scale?: number };

export type ScriptResult = {
  bonuses: BonusCall[];
  /** Statements with an effect beyond plain bonuses: autobonus, autospells, granted skills. */
  mechanics: string[];
  /** Statements whose effect couldn't be worked out, as written. */
  unscored: string[];
};

const UNKNOWN = Number.NaN;

type Token = { kind: "num" | "str" | "id" | "op"; text: string };

function tokenize(source: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  while (i < source.length) {
    const c = source[i];
    if (/\s/.test(c)) {
      i++;
    } else if (c === "/" && source[i + 1] === "/") {
      while (i < source.length && source[i] !== "\n") i++;
    } else if (c === "/" && source[i + 1] === "*") {
      const end = source.indexOf("*/", i + 2);
      i = end < 0 ? source.length : end + 2;
    } else if (c === '"') {
      let j = i + 1;
      let text = "";
      while (j < source.length && source[j] !== '"') {
        if (source[j] === "\\" && j + 1 < source.length) j++;
        text += source[j++];
      }
      tokens.push({ kind: "str", text });
      i = j + 1;
    } else if (/[0-9]/.test(c)) {
      const match = /^(0x[0-9a-fA-F]+|[0-9]+)/.exec(source.slice(i))!;
      tokens.push({ kind: "num", text: match[0] });
      i += match[0].length;
    } else if (/[A-Za-z_.@$'#]/.test(c)) {
      const match = /^[A-Za-z_.@$'#][A-Za-z0-9_.@$'#]*/.exec(source.slice(i))!;
      tokens.push({ kind: "id", text: match[0] });
      i += match[0].length;
    } else {
      const two = source.slice(i, i + 2);
      const op = ["&&", "||", "==", "!=", "<=", ">=", "+=", "-=", "*=", "/=", "++", "--", "<<", ">>"].includes(two)
        ? two
        : c;
      tokens.push({ kind: "op", text: op });
      i += op.length;
    }
  }
  return tokens;
}

const KEYWORD_VALUES: Record<string, (ctx: ScriptContext) => number> = {
  BaseLevel: (ctx) => ctx.baseLevel,
  JobLevel: (ctx) => ctx.jobLevel,
  Class: (ctx) => ctx.jobId,
  BaseJob: (ctx) => ctx.baseJob ?? UNKNOWN,
  BaseClass: (ctx) => ctx.baseClass ?? UNKNOWN,
};

/** Statements that change how the game plays rather than adding numbers. */
const MECHANIC_STATEMENTS = new Set(["autobonus", "autobonus2", "autobonus3", "skill", "bonus_script"]);
/** Statements with no lasting combat effect: client effects and the like. */
const IGNORED_STATEMENTS = new Set(["specialeffect", "specialeffect2", "hateffect", "showscript", "active_transform",
  "transform", "end", "break", "heal", "percentheal", "itemheal", "sc_end", "setarray"]);

class Interpreter {
  private pos = 0;
  private vars = new Map<string, Value>();
  private scale: number | undefined;
  readonly result: ScriptResult = { bonuses: [], mechanics: [], unscored: [] };
  private tokens: Token[];
  private ctx: ScriptContext;

  constructor(tokens: Token[], ctx: ScriptContext) {
    this.tokens = tokens;
    this.ctx = ctx;
  }

  private peek(offset = 0): Token | undefined {
    return this.tokens[this.pos + offset];
  }

  private next(): Token {
    const token = this.tokens[this.pos++];
    if (token === undefined) throw new Error("Unexpected end of script");
    return token;
  }

  private accept(text: string): boolean {
    if (this.peek()?.text === text) {
      this.pos++;
      return true;
    }
    return false;
  }

  private expect(text: string): void {
    const token = this.next();
    if (token.text !== text) throw new Error(`Expected ${text}, found ${token.text}`);
  }

  run(): void {
    while (this.pos < this.tokens.length) this.statement(true);
  }

  /** Runs one statement, or skips it (still parsing it) when live is false. */
  private statement(live: boolean | "unknown"): void {
    const token = this.peek()!;
    if (token.text === ";") {
      this.pos++;
      return;
    }
    if (token.text === "{") {
      this.pos++;
      while (!this.accept("}")) this.statement(live);
      return;
    }
    if (token.text === "if") {
      this.pos++;
      this.expect("(");
      const condition = this.expression();
      this.expect(")");
      const known = !Number.isNaN(condition as number);
      const truth = known && truthy(condition);
      const branch = live === true ? (known ? truth : "unknown") : live;
      this.statement(branch);
      if (this.accept("else")) {
        const otherwise = live === true ? (known ? !truth : "unknown") : live;
        this.statement(otherwise);
      }
      return;
    }
    const start = this.pos;
    if (token.kind === "id" && /^bonus[2-5]?$/.test(token.text)) {
      this.pos++;
      const command = token.text === "bonus" ? 1 : Number(token.text.slice(5));
      const name = this.next().text;
      const args: Value[] = [];
      while (this.accept(",")) args.push(this.expression());
      this.expect(";");
      if (live === false) return;
      const text = this.text(start);
      if (live === "unknown" || args.some((arg) => Number.isNaN(arg as number))) this.result.unscored.push(text);
      else this.result.bonuses.push({ command, name, args, ...this.scale === undefined ? {} : { scale: this.scale } });
      return;
    }
    if (token.text === "refinescale") {
      this.pos++;
      const scale = Number(this.expression());
      this.expect(";");
      if (live === true) this.scale = scale;
      return;
    }
    if (token.kind === "id" && this.peek(1)?.text !== "=" && !/^[.@$]/.test(token.text) &&
      !["+=", "-=", "*=", "/=", "++", "--"].includes(this.peek(1)?.text ?? "")) {
      // Any other command: skip to the end of its statement.
      this.pos++;
      this.skipArguments();
      if (live === false) return;
      const text = this.text(start);
      if (token.text === "norefinescale") this.scale = 0;
      else if (MECHANIC_STATEMENTS.has(token.text)) this.result.mechanics.push(text);
      else if (token.text === "set") this.assignFromSet(start, live);
      else if (!IGNORED_STATEMENTS.has(token.text)) this.result.unscored.push(text);
      return;
    }
    // Assignment to a variable.
    const name = this.next().text;
    const op = this.next().text;
    let value: Value = UNKNOWN;
    if (op === "++" || op === "--") {
      value = Number(this.vars.get(name) ?? 0) + (op === "++" ? 1 : -1);
    } else {
      const right = this.expression();
      const old = Number(this.vars.get(name) ?? 0);
      value = op === "=" ? right : op === "+=" ? old + Number(right) : op === "-=" ? old - Number(right)
        : op === "*=" ? old * Number(right) : Math.trunc(old / Number(right));
    }
    this.accept(";");
    if (live === true) this.vars.set(name, value);
    else if (live === "unknown") this.vars.set(name, UNKNOWN);
  }

  private assignFromSet(start: number, live: true | "unknown"): void {
    // set .@x, <expr>; parsed again from its tokens.
    const saved = this.pos;
    this.pos = start + 1;
    const name = this.next().text;
    this.expect(",");
    const value = this.expression();
    this.vars.set(name, live === true ? value : UNKNOWN);
    this.pos = saved;
  }

  private skipArguments(): void {
    let depth = 0;
    while (this.pos < this.tokens.length) {
      const text = this.next().text;
      if (text === "{" || text === "(") depth++;
      else if (text === "}" || text === ")") depth--;
      else if (text === ";" && depth <= 0) return;
    }
  }

  private text(start: number): string {
    return this.tokens.slice(start, this.pos).map((token) => token.kind === "str" ? `"${token.text}"` : token.text)
      .join(" ").replace(/ ([,;)])/g, "$1").replace(/\( /g, "(");
  }

  private expression(): Value {
    return this.ternary();
  }

  private ternary(): Value {
    const condition = this.binary(0);
    if (!this.accept("?")) return condition;
    const yes = this.expression();
    this.expect(":");
    const no = this.expression();
    if (Number.isNaN(condition as number)) return UNKNOWN;
    return truthy(condition) ? yes : no;
  }

  private static readonly LEVELS: string[][] = [["||"], ["&&"], ["|"], ["&"], ["==", "!="], ["<", ">", "<=", ">="],
    ["<<", ">>"], ["+", "-"], ["*", "/", "%"]];

  private binary(level: number): Value {
    if (level === Interpreter.LEVELS.length) return this.unary();
    let left = this.binary(level + 1);
    while (Interpreter.LEVELS[level].includes(this.peek()?.text ?? "")) {
      const op = this.next().text;
      const right = this.binary(level + 1);
      left = apply(op, left, right);
    }
    return left;
  }

  private unary(): Value {
    if (this.accept("-")) return -Number(this.unary());
    if (this.accept("+")) return Number(this.unary());
    if (this.accept("!")) {
      const value = this.unary();
      return Number.isNaN(value as number) ? UNKNOWN : truthy(value) ? 0 : 1;
    }
    return this.primary();
  }

  private primary(): Value {
    const token = this.next();
    if (token.text === "(") {
      const value = this.expression();
      this.expect(")");
      return value;
    }
    if (token.kind === "num") return Number(token.text);
    if (token.kind === "str") return token.text;
    if (this.peek()?.text === "(") {
      this.pos++;
      const args: Value[] = [];
      if (!this.accept(")")) {
        do args.push(this.expression());
        while (this.accept(","));
        this.expect(")");
      }
      return this.call(token.text, args);
    }
    if (/^[.@$]/.test(token.text)) return this.vars.get(token.text) ?? 0;
    const keyword = KEYWORD_VALUES[token.text];
    if (keyword) return keyword(this.ctx);
    if (token.text.startsWith("Job_")) return this.ctx.jobIds[token.text.slice(4).toUpperCase()] ?? UNKNOWN;
    if (/^EAJL?_/.test(token.text)) return this.ctx.constants?.[token.text] ?? UNKNOWN;
    return token.text;
  }

  private call(name: string, args: Value[]): Value {
    const ctx = this.ctx;
    const slot = (arg: Value) => String(arg);
    switch (name) {
      case "getrefine":
        return ctx.refine;
      case "getequiprefinerycnt":
        return ctx.equipRefines[slot(args[0])] ?? 0;
      case "getequipid":
        return ctx.equipIds[slot(args[0] ?? "EQI_COMPOUND_ON")] ?? -1;
      case "getequipweaponlv":
        return ctx.weaponLevel ?? 0;
      case "isequipped":
        return args.every((id) => ctx.wornIds.includes(Number(id))) ? 1 : 0;
      case "wornrank": {
        const [first, last = first, most = 1] = args.map(Number);
        const ranks = [...new Set(ctx.wornIds)].filter((id) => id >= first && id <= last)
          .map((id) => ctx.rankOf?.(id) ?? 0).sort((a, b) => b - a);
        return ranks[Math.min(most, ranks.length) - 1] ?? 0;
      }
      case "readparam":
        return ctx.params[String(args[0])] ?? UNKNOWN;
      case "getskilllv":
        return ctx.skills[String(args[0])] ?? 0;
      case "getrandomoptinfo":
        return ctx.optionValue ?? UNKNOWN;
      case "getenchantgrade":
        return 0;
      case "vip_status":
        return 0;
      case "eaclass":
        return args.length ? UNKNOWN : ctx.eaclass ?? UNKNOWN;
      case "min":
        return Math.min(...args.map(Number));
      case "max":
        return Math.max(...args.map(Number));
      case "pow":
        return Math.trunc(Number(args[0]) ** Number(args[1]));
      default:
        return UNKNOWN;
    }
  }
}

function truthy(value: Value): boolean {
  return typeof value === "string" ? value !== "" : value !== 0;
}

function apply(op: string, left: Value, right: Value): Value {
  if (op === "==" || op === "!=") {
    if (Number.isNaN(left as number) || Number.isNaN(right as number)) return UNKNOWN;
    const same = typeof left === typeof right ? left === right : Number(left) === Number(right);
    return (op === "==") === same ? 1 : 0;
  }
  const a = Number(left);
  const b = Number(right);
  switch (op) {
    case "&&":
      return Number.isNaN(a) || Number.isNaN(b) ? (a === 0 || b === 0 ? 0 : UNKNOWN) : a && b ? 1 : 0;
    case "||":
      return Number.isNaN(a) || Number.isNaN(b) ? (a || b ? 1 : UNKNOWN) : a || b ? 1 : 0;
    case "|": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a | b;
    case "&": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a & b;
    case "<": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a < b ? 1 : 0;
    case ">": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a > b ? 1 : 0;
    case "<=": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a <= b ? 1 : 0;
    case ">=": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a >= b ? 1 : 0;
    case "<<": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a << b;
    case ">>": return Number.isNaN(a) || Number.isNaN(b) ? UNKNOWN : a >> b;
    case "+": return typeof left === "string" && typeof right === "string" ? left + right : a + b;
    case "-": return a - b;
    case "*": return a * b;
    case "/": return b === 0 ? UNKNOWN : Math.trunc(a / b);
    case "%": return b === 0 ? UNKNOWN : a % b;
    default: return UNKNOWN;
  }
}

/** Runs an item, card, option or combo script and returns the bonuses it gives in this context. */
export function runScript(source: string | undefined, ctx: ScriptContext): ScriptResult {
  if (!source) return { bonuses: [], mechanics: [], unscored: [] };
  const interpreter = new Interpreter(tokenize(source), ctx);
  try {
    interpreter.run();
  } catch (error) {
    interpreter.result.unscored.push(`${source.trim().slice(0, 80)} (${(error as Error).message})`);
  }
  return interpreter.result;
}
