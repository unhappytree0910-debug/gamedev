import { execFileSync, spawn } from "node:child_process";
import { createHash } from "node:crypto";
import { createReadStream, createWriteStream, existsSync } from "node:fs";
import { access, chmod, mkdir, mkdtemp, readFile, rename, rm, writeFile } from "node:fs/promises";
import { setGlobalProxyFromEnv } from "node:http";
import { homedir } from "node:os";
import { basename, dirname, join } from "node:path";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { fileURLToPath, pathToFileURL } from "node:url";

const folder = fileURLToPath(new URL("../.tooling/editors/", import.meta.url));
const jsfxrRoot = "jsfxr-b7b6aa27d62f8f356db267276bf54b451555c49d";
const downloads = {
  tiled: {
    url: "https://github.com/mapeditor/tiled/releases/download/v1.12.2/Tiled-1.12.2_Linux_x86_64.AppImage",
    sha256: "5e0edbff61314f41af3c72c21ec006b363cf12047cc9cfb5bbd63a98bca3721c",
  },
  libresprite: {
    url: "https://github.com/LibreSprite/LibreSprite/releases/download/v1.3/libresprite-v1.3-linux-x86_64.AppImage",
    sha256: "fd90bddda8135fe00f4a9a9c8c9ebd48f9b07e8782ab269be5c9efb1a851af30",
  },
  audacity: {
    url: "https://github.com/audacity/audacity/releases/download/Audacity-4.0.2/audacity-linux-4.0.2-x86_64.AppImage",
    sha256: "a5f8787aa13cdb500a60fc013403b986776876b960cca962bc6e7fff066172f3",
  },
  ldtk: {
    url: "https://github.com/deepnight/ldtk/releases/download/v1.5.3/ubuntu-distribution.zip",
    sha256: "8bb1c870ab35d2cadfbf08a119d3049e7986a2a80558d2610babc67fcd502566",
    archiveEntry: "LDtk 1.5.3 installer.AppImage",
    binarySha256: "8b5cd2b5a4ba38f93be118ae8fffad343533e0a435c73ce3a779289293a737d3",
  },
  itch: {
    url: "https://broth.itch.zone/itch/linux-amd64/26.22.0/archive.zip",
    sha256: "20cae4918012fe5fea5a0ca428c62b84eff9cbf9baf381c07b4181ab6b5e77f8",
    kind: "directory",
    entry: "itch",
  },
  jsfxr: {
    url: "https://codeload.github.com/chr15m/jsfxr/zip/b7b6aa27d62f8f356db267276bf54b451555c49d",
    sha256: "51060342168feb24df46e2a44065c289445d09b65824c5289a7a89a18b7d7eb8",
    kind: "directory",
    entry: "index.html",
    files: ["index.html", "riffwave.js", "sfxr.js", "logo.svg", "icon.png", "UNLICENSE"],
  },
};
const chipToneURL = "https://sfbgames.itch.io/chiptone";

async function checksum(path) {
  const hash = createHash("sha256");
  for await (const chunk of createReadStream(path)) hash.update(chunk);
  return hash.digest("hex");
}

async function download(url, sha256, path) {
  const response = await fetch(url, { signal: AbortSignal.timeout(180_000) });
  if (!response.ok || !response.body) throw new Error(`Download returned ${response.status} for ${url}`);
  await pipeline(Readable.fromWeb(response.body), createWriteStream(path));
  if (await checksum(path) !== sha256) throw new Error(`Incorrect SHA-256 for ${url}`);
}

function installPath(name) {
  return downloads[name].kind === "directory" ? join(folder, name) : join(folder, `${name}.AppImage`);
}

async function installDirectory(name, config, scratch, archive, target) {
  const unpacked = join(scratch, "unpacked");
  await mkdir(unpacked);
  if (name === "jsfxr") {
    execFileSync("unzip", ["-qj", archive, ...config.files.map((name) => `${jsfxrRoot}/${name}`), "-d", unpacked]);
    const html = await readFile(join(unpacked, config.entry), "utf8");
    await writeFile(join(unpacked, config.entry), html.replace('href="/icon.png"', 'href="icon.png"'));
  } else {
    execFileSync("unzip", ["-q", archive, "-d", unpacked]);
    await chmod(join(unpacked, config.entry), 0o755);
  }
  await access(join(unpacked, config.entry));
  await writeFile(join(unpacked, ".archive-sha256"), config.sha256);
  const old = join(scratch, "previous");
  if (existsSync(target)) await rename(target, old);
  try {
    await rename(unpacked, target);
  } catch (error) {
    if (existsSync(old)) await rename(old, target);
    throw error;
  }
}

async function install(name) {
  const config = downloads[name];
  const target = installPath(name);
  if (config.kind === "directory") {
    const stamp = await readFile(join(target, ".archive-sha256"), "utf8").catch(() => "");
    if (stamp === config.sha256 && existsSync(join(target, config.entry))) {
      console.log(`${name}: cached installation`);
      return;
    }
  } else if (await checksum(target).catch(() => "") === (config.binarySha256 ?? config.sha256)) {
    await chmod(target, 0o755);
    console.log(`${name}: verified cached AppImage`);
    return;
  }

  const scratch = await mkdtemp(join(folder, `${name}-`));
  try {
    const archive = join(scratch, "release");
    await download(config.url, config.sha256, archive);
    if (config.kind === "directory") {
      await installDirectory(name, config, scratch, archive, target);
    } else {
      const binary = config.archiveEntry ? join(scratch, basename(config.archiveEntry)) : archive;
      if (config.archiveEntry) {
        execFileSync("unzip", ["-qj", archive, config.archiveEntry, "-d", dirname(binary)]);
        if (await checksum(binary) !== config.binarySha256) throw new Error(`Incorrect binary hash for ${name}`);
      }
      await chmod(binary, 0o755);
      await rename(binary, target);
    }
    console.log(`${name}: installed and verified`);
  } finally {
    await rm(scratch, { recursive: true, force: true });
  }
}

async function installChipToneLauncher() {
  const applications = join(process.env.XDG_DATA_HOME || join(homedir(), ".local/share"), "applications");
  await mkdir(applications, { recursive: true });
  await writeFile(join(applications, "gamedev-chiptone.desktop"), [
    "[Desktop Entry]",
    "Type=Application",
    "Name=ChipTone",
    "Comment=Game sound effects generator",
    `Exec=chromium --app=${chipToneURL}`,
    "Icon=audio-x-generic",
    "Terminal=false",
    "Categories=AudioVideo;Audio;",
    "",
  ].join("\n"));
  console.log("chiptone: official online editor launcher installed");
}

async function run(command, args) {
  const child = spawn(command, args, { stdio: "inherit" });
  const code = await new Promise((done, reject) => {
    child.once("error", reject);
    child.once("exit", (status) => done(status ?? 1));
  });
  process.exitCode = code;
}

const [command = "", ...args] = process.argv.slice(2);
if (process.platform !== "linux" || process.arch !== "x64") {
  throw new Error("These tools require Linux on x86-64. See docs/toolchain.md for other platforms.");
}
if (command === "--install") {
  const selected = [...new Set(args.length ? args : [...Object.keys(downloads), "chiptone"])];
  for (const name of selected) {
    if (name !== "chiptone" && !Object.hasOwn(downloads, name)) throw new Error(`Unknown tool: ${name}`);
  }
  setGlobalProxyFromEnv();
  await mkdir(folder, { recursive: true });
  const results = await Promise.allSettled(selected.map((name) =>
    name === "chiptone" ? installChipToneLauncher() : install(name)));
  const failures = results.flatMap((result) => result.status === "rejected" ? [result.reason] : []);
  if (failures.length) throw new AggregateError(failures, "A tool could not be installed.");
} else if (command === "chiptone" || command === "jsfxr") {
  const localPage = join(installPath("jsfxr"), downloads.jsfxr.entry);
  if (command === "jsfxr") await access(localPage);
  const page = command === "jsfxr" ? pathToFileURL(localPage).href : chipToneURL;
  await run("chromium", [`--user-data-dir=${join(folder, "web-profile")}`, `--app=${page}`, ...args]);
} else if (Object.hasOwn(downloads, command)) {
  const config = downloads[command];
  const target = installPath(command);
  const path = config.kind === "directory" ? join(target, config.entry) : target;
  await access(path).catch(() => { throw new Error(`Install ${command} with npm run tools:install -- ${command}`); });
  const flags = config.kind === "directory" ? [] : ["--appimage-extract-and-run"];
  await run(path, [...flags, ...args]);
} else {
  throw new Error("Usage: npm run tools:run -- <tiled|libresprite|audacity|ldtk|itch|jsfxr|chiptone> [arguments]");
}
