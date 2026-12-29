import { build } from 'esbuild';
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
const [input, output] = process.argv.slice(2);
const bundle = await build({
  entryPoints: [fileURLToPath(new URL('./hydraulic-demo.mjs', import.meta.url))],
  bundle: true,
  write: false,
  minify: true,
  legalComments: 'inline',
  define: { MODEL_BASE64: JSON.stringify(readFileSync(input).toString('base64')) },
});
const license = readFileSync(
  fileURLToPath(new URL('./node_modules/three/LICENSE', import.meta.url)),
  'utf8',
);
writeFileSync(
  output,
  `<!doctype html><html lang="vi"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bob X · Máy xúc</title>
<style>
*{box-sizing:border-box}body{margin:0;font:15px system-ui;color:#152c3a;background:#e8eef1;display:grid;grid-template:68px 1fr/1fr 305px;height:100dvh}
header{grid-column:1/-1;display:flex;align-items:center;gap:18px;padding:0 4vw;background:#122b39;color:white}
b{font-size:21px;color:#ffbf37;letter-spacing:1px}header span{margin-left:auto;color:#ace2cc;font-size:13px}
main{position:relative;background:radial-gradient(ellipse at 45% 44%,#fff,#d3e0e6);min-width:0;min-height:0}
canvas{position:absolute;inset:0}small{position:absolute;bottom:12px;left:20px;pointer-events:none;z-index:1;color:#446075}
aside{background:#fff;padding:24px;overflow:auto}h2{margin:0 0 24px;font-size:19px}
label{display:grid;grid-template-columns:1fr auto;margin:18px 0;gap:8px}input{grid-column:1/-1;width:100%;accent-color:#cb6800;margin:0}
output,strong{font-variant-numeric:tabular-nums}section{padding:14px 12px;background:#eff4f6;border-radius:10px;font-size:14px}
p{display:flex;justify-content:space-between;margin:6px 0}footer{display:flex;gap:8px;margin-top:22px}
button{border:0;padding:12px;border-radius:9px;font:inherit;font-weight:600;background:#edf2f4;color:inherit;cursor:pointer;flex:1}
#play{background:#ffbf37;flex:1.5}
@media(max-width:760px){body{grid-template:52px minmax(220px,1fr) auto/1fr}aside{padding:14px 18px}h2{display:none}#controls{display:grid;grid-template-columns:1fr 1fr;gap:0 20px}label{margin:8px 0}section{margin-top:10px;padding:4px 12px}footer{margin-top:10px}header{gap:10px;font-size:13px}small{font-size:11px;bottom:5px}}
</style>
<header><b>BOB X</b> Máy xúc <span id="status">Đang tải…</span></header>
<main id="stage"><small>Kéo để xoay góc nhìn · Cuộn hoặc chụm để thu phóng</small></main>
<aside><h2>Điều khiển khớp</h2><div id="controls"></div>
<section>Khoảng cách hai chốt<p>Cần chính <strong id="LIFT"></strong></p><p>Cần phụ <strong id="EXTEND"></strong></p><p>Gầu <strong id="CURL"></strong></p></section>
<footer><button id="play">Chạy thử</button><button id="reset">Đặt lại</button></footer></aside>
<!-- ${license} --><script>${bundle.outputFiles[0].text.replaceAll('</script', '<\\/script')}</script></html>`,
);
