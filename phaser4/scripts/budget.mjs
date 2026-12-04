import { readFile, readdir } from "node:fs/promises";
import { join } from "node:path";
import { fileURLToPath } from "node:url";
import { gzipSync } from "node:zlib";

const dir = fileURLToPath(new URL("../dist/assets/", import.meta.url));
const files = await readdir(dir);
const sources = files.filter((name) => /\.(?:js|css)$/.test(name));
if (sources.length === 0) throw new Error("Missing Vite output. Run npm run build.");
const buffers = await Promise.all(sources.map((file) => readFile(join(dir, file))));
const total = buffers.reduce((size, bytes) => size + gzipSync(bytes).length, 0);
const limit = 425 * 1024;
console.log(`Gzipped JS and CSS: ${(total / 1024).toFixed(1)} / ${limit / 1024} KiB`);
if (total > limit) throw new Error("Build exceeds the starter's JavaScript and CSS budget.");
