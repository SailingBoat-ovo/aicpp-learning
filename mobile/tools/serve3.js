const http = require("http");
const fs = require("fs");
const path = require("path");
const root = path.resolve("G:/APPS/编程/C++教程/mobile/www");
const types = {".html":"text/html; charset=utf-8", ".js":"text/javascript; charset=utf-8",
  ".mjs":"text/javascript; charset=utf-8",
  ".css":"text/css; charset=utf-8", ".json":"application/json; charset=utf-8",
  ".png":"image/png", ".jpg":"image/jpeg", ".svg":"image/svg+xml",
  ".wasm":"application/wasm", ".zip":"application/zip"};
const srv = http.createServer((req, res) => {
  try {
    let p = decodeURIComponent(req.url.split("?")[0]);
    if (p === "/") p = "/index.html";
    const f = path.resolve(root, "." + p);
    if (!f.startsWith(root)) { res.writeHead(403); res.end(); return; }
    fs.readFile(f, (e, d) => {
      if (e) {
        console.log("[404]", p);
        res.writeHead(404, {"Content-Type": "text/plain"});
        res.end("not found: " + p);
        return;
      }
      console.log("[200]", p, (d.length/1024).toFixed(0) + "KB");
      res.writeHead(200, {
        "Content-Type": types[path.extname(f).toLowerCase()] || "application/octet-stream",
        "Content-Length": d.length,
        "Access-Control-Allow-Origin": "*"
      });
      res.end(req.method === "HEAD" ? undefined : d);
    });
  } catch (err) {
    console.error("[handler]", err.message);
    try { res.writeHead(500); res.end(); } catch (_) {}
  }
});
srv.on("clientError", (err, sock) => { console.log("[clientError]", err.code); sock.end(); });
srv.on("error", err => { console.error("[srvError]", err.message); process.exit(1); });
srv.listen(18082, "127.0.0.1", () => console.log("READY on http://127.0.0.1:18082"));