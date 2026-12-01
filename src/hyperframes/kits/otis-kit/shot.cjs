// node shot.cjs <out.png> <page.html> [scale]   -> 1280x720 layout, scale 3 = 3840x2160 with HyperFrames' bundled headless Chrome
const path = require("path"), fs = require("fs"), os = require("os");
const puppeteer = require("puppeteer-core");
const base = path.join(os.homedir(), ".cache/hyperframes/chrome/chrome-headless-shell");
const ver = fs.readdirSync(base).find((d) => d.startsWith("mac_arm"));
const exe = path.join(base, ver, "chrome-headless-shell-mac-arm64", "chrome-headless-shell");
(async () => {
  const [out, page] = process.argv.slice(2);
  const b = await puppeteer.launch({ executablePath: exe, headless: true, args: ["--no-sandbox"] });
  const p = await b.newPage();
  await p.setViewport({ width: 1280, height: 720, deviceScaleFactor: +process.argv[4] || 1 });
  await p.goto("file://" + path.resolve(page), { waitUntil: "networkidle0" });
  await p.screenshot({ path: out });
  await b.close();
})();
