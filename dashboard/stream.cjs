const { chromium } = require("playwright-core");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const fs = require("node:fs");
const wait = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
async function run() {
  const dir = process.env.CHEF_DATA;
  const url = fs.readFileSync(dir + "/url", "utf8").trim();
  const browser = await chromium.launch({
    executablePath: process.env.CHROMIUM || "/usr/bin/chromium",
  });
  const page = await browser.newPage({
    viewport: { width: 1920, height: 1080 },
  });
  await page.route("**/*", (r) =>
    new URL(r.request().url()).origin === url ? r.continue() : r.abort(),
  );
  await page.goto(url + "/?source");
  await page.waitForSelector("section h1");
  const encoder = spawn(
    "ffmpeg",
    [
      "-loglevel",
      "error",
      "-f",
      "image2pipe",
      "-framerate",
      "4",
      "-vcodec",
      "mjpeg",
      "-i",
      "pipe:0",
      "-an",
      "-vf",
      "fps=24,format=yuv420p",
      "-c:v",
      "libx264",
      "-threads",
      "4",
      "-preset",
      "veryfast",
      "-tune",
      "zerolatency",
      "-crf",
      "18",
      "-g",
      "24",
      "-sc_threshold",
      "0",
      "-f",
      "hls",
      "-hls_time",
      "1",
      "-hls_list_size",
      "8",
      "-hls_delete_threshold",
      "6",
      "-hls_start_number_source",
      "epoch",
      "-hls_flags",
      "delete_segments+temp_file+independent_segments",
      "live.m3u8",
    ],
    { cwd: dir, stdio: ["pipe", "ignore", "inherit"] },
  );
  try {
    const until = Number(process.env.CHEF_UNTIL) * 1000;
    let next = Date.now();
    while (Date.now() < until && encoder.exitCode === null) {
      const jpeg = await page.screenshot({
        type: "jpeg",
        quality: 94,
        timeout: 5000,
      });
      if (!encoder.stdin.write(jpeg)) await once(encoder.stdin, "drain");
      next += 250;
      await wait(Math.max(0, next - Date.now()));
    }
  } finally {
    encoder.stdin.end();
    await browser.close();
  }
}
run().catch((e) => {
  console.error(e);
  process.exit(1);
});
