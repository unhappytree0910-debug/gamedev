import { defineConfig } from "vite";

export default defineConfig({
  base: "./",
  optimizeDeps: { entries: ["index.html"] },
  server: { watch: { ignored: ["**/work/**", "**/outputs/**"] } },
  build: { license: { fileName: "Phaser-LICENSE.md" } },
});
