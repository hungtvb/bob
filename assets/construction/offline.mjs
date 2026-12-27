import { build } from "esbuild";
import fs from "node:fs";
let html = fs.readFileSync("viewer.html", "utf8");
let source = html.split('<script type="module">')[1].split("</script>")[0];
let files = Object.fromEntries(
  ["glb", "loads"].flatMap((folder) =>
    fs
      .readdirSync(folder)
      .filter((n) => n.endsWith(".glb"))
      .map((n) => [
        folder + "/" + n,
        fs.readFileSync(folder + "/" + n).toString("base64"),
      ]),
  ),
);
source = source.replaceAll("new GLTFLoader().loadAsync(", "embedded(");
source =
  "const payload=" +
  JSON.stringify(files) +
  '; function embedded(url){return new GLTFLoader().parseAsync(Uint8Array.from(atob(payload[url]),x=>x.charCodeAt(0)).buffer,"")}\n' +
  source;
let out = await build({
  stdin: { contents: source, resolveDir: process.cwd() },
  bundle: true,
  format: "esm",
  write: false,
  minify: true,
});
const license = fs.readFileSync("node_modules/three/LICENSE", "utf8");
fs.writeFileSync(
  process.argv[2] || "Construction-Viewer.html",
  html.split('<script type="importmap">')[0] +
    "<!--" +
    license +
    '--><script type="module">' +
    out.outputFiles[0].text.replaceAll("</script", "<\\/script") +
    "</script></html>",
);
