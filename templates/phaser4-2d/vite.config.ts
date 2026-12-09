import { defineConfig } from "vite";

export default defineConfig(({ mode }) => ({
  base: "./",
  optimizeDeps: { entries: ["index.html"] },
  server: { watch: { ignored: ["**/work/**", "**/outputs/**"] } },
  build: mode === "sensory"
    ? { outDir: "work/sensory-dist", copyPublicDir: false, rolldownOptions: { input: "sensory.html" } }
    : { license: { fileName: "Phaser-LICENSE.md" } },
}));
