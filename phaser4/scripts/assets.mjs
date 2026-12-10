import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { mkdir, mkdtemp, readFile, readdir, rename, rm, writeFile } from "node:fs/promises";
import { dirname, isAbsolute, join, relative, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { isDeepStrictEqual } from "node:util";

const root = fileURLToPath(new URL("../", import.meta.url));
const output = join(root, "public/assets/sandbox");
const library = join(root, "assets/library");
const recipe = await readFile(join(root, "assets/runtime.json"));
const { atlas, images, audio } = JSON.parse(recipe);
const packs = JSON.parse(await readFile(join(root, "assets/packs.json"), "utf8"));
const building = process.argv[2] === "--build";
const hash = (bytes) => createHash("sha256").update(bytes).digest("hex");

async function listFiles(path) {
  const entries = await readdir(path, { withFileTypes: true });
  const children = await Promise.all(entries.map((entry) => {
    const child = join(path, entry.name);
    return entry.isDirectory() ? listFiles(child) : [child];
  }));
  return children.flat().sort();
}

function input(source) {
  const path = resolve(library, source);
  const offset = relative(library, path);
  if (!offset || offset === ".." || offset.startsWith(`..${sep}`) || isAbsolute(offset)) {
    throw new Error(`Invalid asset path: ${source}`);
  }
  return path;
}

const names = ["atlas", "manifest", ...Object.keys(images), ...Object.keys(audio)];
if (new Set(names).size !== names.length || names.some((name) => !/^[a-z][a-z0-9_-]*$/.test(name))) {
  throw new Error("Runtime asset names must be unique and contain only URL-safe characters.");
}
async function verifyPacks() {
  for (const pack of packs) {
    const directory = join(library, pack.id);
    const files = await listFiles(directory);
    if (files.length !== pack.files || !files.some((file) => /license/i.test(file))) {
      throw new Error(`Check the source files and license in ${relative(root, directory)}.`);
    }
  }
}

async function readAsset(path) {
  try {
    return await readFile(path);
  } catch (error) {
    if (!building && error.code === "ENOENT") return null;
    throw error;
  }
}

const inputs = {
  "assets/runtime.json": hash(recipe),
  ...Object.fromEntries(await Promise.all(
    [...Object.values(atlas), ...Object.values(images), ...Object.values(audio)].map(async (path) => {
      const bytes = await readAsset(input(path));
      return [path, bytes === null ? null : hash(bytes)];
    }),
  )),
};

const outputs = [
  "atlas.png", "atlas.json",
  ...Object.keys(images).map((key) => `${key}.png`),
  ...Object.keys(audio).flatMap((key) => [`${key}.ogg`, `${key}.mp3`]),
].sort();

async function snapshot(directory) {
  return Object.fromEntries(await Promise.all(outputs.map(async (name) => {
    const path = join(directory, name);
    const bytes = await readAsset(path);
    if (bytes === null) return [name, null];
    if (!bytes.length || bytes.length > 128 * 1024) {
      throw new Error(`Asset file size limit: ${relative(root, path)}`);
    }
    return [name, { bytes: bytes.length, sha256: hash(bytes) }];
  })));
}

function differences(recorded, current, kind, prefix) {
  const issues = [];
  for (const name of new Set([...Object.keys(current), ...Object.keys(recorded)])) {
    const path = relative(root, kind === "input" && name === "assets/runtime.json"
      ? join(root, name) : join(prefix, name));
    if (!Object.hasOwn(current, name)) issues.push(`Obsolete manifest ${kind} entry: ${path}`);
    else if (current[name] === null) issues.push(`Missing ${kind} file: ${path}`);
    else if (!Object.hasOwn(recorded, name)) issues.push(`Missing manifest ${kind} entry: ${path}`);
    else if (!isDeepStrictEqual(current[name], recorded[name])) issues.push(`Changed ${kind}: ${path}`);
  }
  return issues;
}

async function manifestIssues() {
  const path = join(output, "manifest.json");
  const displayPath = relative(root, path);
  const bytes = await readAsset(path);
  if (bytes === null) return [`Missing asset manifest: ${displayPath}`];
  let manifest;
  try {
    manifest = JSON.parse(bytes);
  } catch {
    return [`Invalid asset manifest JSON: ${displayPath}`];
  }
  const isRecord = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
  if (!isRecord(manifest) || Object.keys(manifest).length !== 2 ||
      !isRecord(manifest.inputs) || !isRecord(manifest.artifacts)) {
    return [`Invalid asset manifest structure: ${displayPath}`];
  }
  const expectedFiles = new Set([path, ...outputs.map((name) => join(output, name))]);
  const unexpectedFiles = (await listFiles(output)).filter((file) => !expectedFiles.has(file));
  return [
    ...differences(manifest.inputs, inputs, "input", library),
    ...differences(manifest.artifacts, await snapshot(output), "artifact", output),
    ...unexpectedFiles.map((file) => `Unlisted runtime file: ${relative(root, file)}`),
  ];
}

if (building) {
  await verifyPacks();
  const staging = join(root, ".tooling");
  await mkdir(staging, { recursive: true });
  const temp = await mkdtemp(join(staging, "assets-"));
  try {
    const frames = Object.entries(atlas);
    for (const [, path] of frames) {
      const size = execFileSync("magick", ["identify", "-format", "%wx%h", input(path)], { encoding: "utf8" });
      if (size !== "16x16") throw new Error(`Atlas frame must be 16×16: ${path}`);
    }
    execFileSync("magick", [
      ...frames.map(([, path]) => input(path)), "+append", "-strip", `PNG32:${join(temp, "atlas.png")}`,
    ]);
    const rectangles = Object.fromEntries(frames.map(([key], index) => [key, {
      frame: { x: index * 16, y: 0, w: 16, h: 16 }, rotated: false, trimmed: false,
      spriteSourceSize: { x: 0, y: 0, w: 16, h: 16 }, sourceSize: { w: 16, h: 16 },
    }]));
    const atlasFile = { frames: rectangles, meta: { image: "atlas.png", size: { w: frames.length * 16, h: 16 } } };
    await writeFile(join(temp, "atlas.json"), `${JSON.stringify(atlasFile, null, 2)}\n`);
    for (const [key, path] of Object.entries(images)) {
      execFileSync("magick", [input(path), "-resize", "64x64>", "-strip", `PNG32:${join(temp, `${key}.png`)}`]);
    }
    for (const [key, path] of Object.entries(audio)) {
      for (const [extension, codec] of [["ogg", "libvorbis"], ["mp3", "libmp3lame"]]) {
        execFileSync("ffmpeg", ["-v", "error", "-i", input(path), "-ac", "1", "-ar", "44100",
          "-af", "volume=-3dB", "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-c:a", codec, "-b:a", "96k", join(temp, `${key}.${extension}`)]);
      }
    }
    const artifacts = await snapshot(temp);
    await writeFile(join(temp, "manifest.json"), `${JSON.stringify({ inputs, artifacts }, null, 2)}\n`);
    await mkdir(dirname(output), { recursive: true });
    await mkdir(output, { recursive: true });
    for (const name of [...outputs, "manifest.json"]) await rename(join(temp, name), join(output, name));
  } finally {
    await rm(temp, { recursive: true, force: true });
  }
} else {
  const issues = await manifestIssues();
  if (issues.length) {
    console.error([...issues, "Remove unlisted files from the runtime folder. Run npm run assets:build after restoring any missing inputs."].join("\n"));
    process.exitCode = 1;
  } else {
    await verifyPacks();
  }
}
if (!process.exitCode) console.log(`${packs.length} source packs and ${outputs.length} runtime files verified.`);
