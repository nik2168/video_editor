// Assembles compositions/zone.html from build/zone.src.html + assets/pages/pages.json
// (phrase boxes captured from the real Anthropic post). Re-run after recapturing pages.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = join(dirname(fileURLToPath(import.meta.url)), "..");
const pages = JSON.parse(readFileSync(join(root, "assets/pages/pages.json"), "utf8"));
const src = readFileSync(join(root, "build/zone.src.html"), "utf8");
if (!src.includes("/*PAGES_JSON*/ null")) throw new Error("marker missing");
writeFileSync(join(root, "compositions/zone.html"), src.replace("/*PAGES_JSON*/ null", JSON.stringify(pages)));
console.log("compositions/zone.html written");
