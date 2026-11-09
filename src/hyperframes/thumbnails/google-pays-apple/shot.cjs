// node shot.cjs <out.png> [page.html]  ->  1280x720 screenshot of a thumbnail page (default thumb.html)
const puppeteer = require(require("path").join(process.env.HOME, ".npm/_npx/057719ec5b9b5cc4/node_modules/puppeteer-core"));
const fs = require("fs"), CH = `${process.env.HOME}/.cache/hyperframes/chrome/chrome-headless-shell`;
const v = fs.readdirSync(CH).filter((x) => x.startsWith("mac_arm-")).sort().pop();
(async () => {
  const b = await puppeteer.launch({ executablePath: `${CH}/${v}/chrome-headless-shell-mac-arm64/chrome-headless-shell`, args: ["--allow-file-access-from-files"] });
  const p = await b.newPage(); await p.setViewport({ width: +(process.env.W || 1280), height: +(process.env.H || 720), deviceScaleFactor: 1 });  // W=1080 H=1920 for a Short
  await p.goto("file://" + __dirname + "/" + (process.argv[3] || "thumb.html").replace(/^([^?]*)/, (m) => m), { waitUntil: "networkidle0" }); await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: process.argv[2] || "thumbnail.png" }); await b.close();
})();
