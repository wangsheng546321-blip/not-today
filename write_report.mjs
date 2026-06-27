const fs = require("fs");
const html = `<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="UTF-8"><title>test</title></head>
<body><p>Hello World</p></body>
</html>`;
fs.writeFileSync("C:\\codex.list\\test.html", html, "utf-8");
console.log("File written successfully");
