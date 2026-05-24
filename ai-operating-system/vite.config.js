const { defineConfig } = require("vite");
const react = require("@vitejs/plugin-react");
const os = require("os");
const path = require("path");

module.exports = defineConfig({
  plugins: [react()],
  cacheDir: path.join(os.tmpdir(), "ai-desktop-assistant-vite-cache")
});