const express = require("express");
const path = require("path");
const os = require("os");

const app = express();
const port = process.env.PORT || 3000;
const rootDir = path.join(__dirname);

app.use(express.static(rootDir));

app.get("/status", (req, res) => {
  res.json({ status: "running" });
});

app.listen(port, () => {
  console.log(`Server running on http://localhost:${port}`);
  const interfaces = os.networkInterfaces();
  Object.keys(interfaces).forEach((name) => {
    interfaces[name].forEach((iface) => {
      if (iface.family === "IPv4" && !iface.internal) {
        console.log(`Access from other devices: http://${iface.address}:${port}`);
      }
    });
  });
});
