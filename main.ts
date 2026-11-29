import { execFileSync } from "node:child_process";
import { existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));

function pickOutputDir(): string {
  const fromEnv = process.env.MAKEFUN_OUTPUT_DIR;
  if (fromEnv) return fromEnv;
  if (existsSync("/output")) return "/output";
  return here;
}

const outDir = pickOutputDir();
mkdirSync(outDir, { recursive: true });
const outPath = join(outDir, "entry.png");

execFileSync("python3", [join(here, "render.py"), outPath], {
  stdio: "inherit",
  cwd: here,
});

console.log("wrote " + outPath);
