import { access, mkdtemp, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { test as base } from "@playwright/test";
import { createServer, type PreviewServer, preview, type ViteDevServer } from "vite";

export { expect } from "@playwright/test";

export type AppServerOptions = { appServerMode: "development" | "production" };

const root = fileURLToPath(new URL("../", import.meta.url));
const listen = { host: "127.0.0.1", port: 0, strictPort: true };

export const test = base.extend<Record<never, never>, AppServerOptions & { appURL: string }>({
  appServerMode: ["development", { option: true, scope: "worker" }],
  appURL: [async ({ appServerMode }, use) => {
    let server: ViteDevServer | PreviewServer | undefined;
    let cacheDir: string | undefined;
    const config = { root, logLevel: "warn" } as const;
    try {
      if (appServerMode === "production") {
        server = await preview({ ...config, base: "/preview/", preview: listen });
        await access(resolve(root, server.config.build.outDir, "index.html")).catch((error) => {
          throw new Error("Missing Vite output. Run npm run build before the production tests.", { cause: error });
        });
      } else {
        cacheDir = await mkdtemp(join(tmpdir(), "gamedev-vite-"));
        server = await createServer({ ...config, cacheDir, server: listen });
        await server.listen();
      }
      const address = server.httpServer?.address();
      if (!address || typeof address === "string") throw new Error("Vite did not open a TCP port.");
      await use(`http://${listen.host}:${address.port}${server.config.base}`);
    } finally {
      try {
        await server?.close();
      } finally {
        if (cacheDir) await rm(cacheDir, { recursive: true, force: true });
      }
    }
  }, { scope: "worker" }],
  baseURL: async ({ appURL }, use) => {
    await use(appURL);
  },
});
