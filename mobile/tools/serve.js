const http = require("http");
const fs = require("fs");
const path = require("path");
const root = process.cwd();
const types = {".html":"text/html; charset=utf-8", ".js":"text/javascript; charset=utf-8",
  ".css":"text/css; charset=utf-8", ".json":"application/json; charset=utf-8",
  ".png":"image/png", ".jpg":"image/jpeg", ".svg":"image/svg+xml"};
const srv = http.createServer((req,res)=>{
  let p = decodeURIComponent(req.url.split("?")[0]);
  if (p === "/") p = "/index.html";
  const f = path.join(root, p);
  if (!f.startsWith(root)) { res.writeHead(403); return res.end("forbidden"); }
  fs.readFile(f, (e,d)=>{
    if (e) { res.writeHead(404); return res.end("not found"); }
    res.writeHead(200, {"Content-Type": types[path.extname(f)] || "application/octet-stream"});
    res.end(d);
  });
});
srv.listen(18080, ()=>console.log("serving on http://127.0.0.1:18080"));