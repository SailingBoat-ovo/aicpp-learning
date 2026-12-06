const http = require("http");
const fs = require("fs");
const path = require("path");
const root = path.resolve("G:/APPS/编程/C++教程/mobile/www");
const types = {".html":"text/html; charset=utf-8", ".js":"text/javascript; charset=utf-8",
  ".css":"text/css; charset=utf-8", ".json":"application/json; charset=utf-8",
  ".png":"image/png", ".jpg":"image/jpeg", ".svg":"image/svg+xml",
  ".wasm":"application/wasm", ".zip":"application/zip", ".mjs":"text/javascript; charset=utf-8"};
const srv = http.createServer((req,res)=>{
  let p = decodeURIComponent(req.url.split("?")[0]);
  if (p === "/") p = "/index.html";
  const f = path.resolve(root, "." + p);
  if (!f.startsWith(root)) { res.writeHead(403); return res.end("forbidden"); }
  fs.readFile(f, (e,d)=>{
    if (e) { res.writeHead(404); return res.end("not found: " + p); }
    res.writeHead(200, {"Content-Type": types[path.extname(f)] || "application/octet-stream"});
    res.end(d);
  });
});
srv.listen(18081, ()=>console.log("serving " + root + " on :18081"));