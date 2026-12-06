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
    fs.stat(f, (e, st) => {
      if (e || !st.isFile()) {
        res.writeHead(404, {"Content-Type": "text/plain"});
        res.end("not found");
        return;
      }
      const type = types[path.extname(f).toLowerCase()] || "application/octet-stream";
      const range = req.headers.range;
      if (range) {
        // 206 Partial Content —— Chrome fetch 对大文件的标准要求
        const m = range.match(/bytes=(\d*)-(\d*)/);
        let start = m[1] ? parseInt(m[1], 10) : 0;
        let end = m[2] ? parseInt(m[2], 10) : st.size - 1;
        if (start >= st.size || end >= st.size || start > end) {
          res.writeHead(416, {"Content-Range": "bytes */" + st.size});
          res.end();
          return;
        }
        const stream = fs.createReadStream(f, { start, end });
        res.writeHead(206, {
          "Content-Type": type,
          "Content-Range": "bytes " + start + "-" + end + "/" + st.size,
          "Content-Length": end - start + 1,
          "Accept-Ranges": "bytes"
        });
        stream.pipe(res);
      } else {
        res.writeHead(200, {
          "Content-Type": type,
          "Content-Length": st.size,
          "Accept-Ranges": "bytes"
        });
        fs.createReadStream(f).pipe(res);
      }
    });
  } catch (err) {
    try { res.writeHead(500); res.end(); } catch (_) {}
  }
});
srv.on("error", err => { console.error("[srvError]", err.message); process.exit(1); });
srv.listen(18082, "127.0.0.1", () => console.log("READY (range-capable)"));