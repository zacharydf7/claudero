import { connect } from "node:net";

export type ServerState = { name: string; up: boolean };
export type Probe = () => Promise<ServerState[]>;

function portIsOpen(host: string, port: number, timeoutMs: number): Promise<boolean> {
  return new Promise((resolve) => {
    const socket = connect({ host, port });
    const finish = (open: boolean) => {
      socket.destroy();
      resolve(open);
    };
    socket.setTimeout(timeoutMs, () => finish(false));
    socket.once("connect", () => finish(true));
    socket.once("error", () => finish(false));
  });
}

/** Checks that the login, char and map servers accept TCP connections (compose service names by default). */
export function tcpProbe(env: NodeJS.ProcessEnv, timeoutMs = 1500): Probe {
  const targets = [
    { name: "Login", host: env.LOGIN_HOST ?? "login", port: 6900 },
    { name: "Char", host: env.CHAR_HOST ?? "char", port: 6121 },
    { name: "Map", host: env.MAP_HOST ?? "map", port: 5121 },
  ];
  return () => Promise.all(targets.map(async (t) => ({ name: t.name, up: await portIsOpen(t.host, t.port, timeoutMs) })));
}
