const { contextBridge } = require("electron");

contextBridge.exposeInMainWorld("assistantShell", {
  platform: process.platform
});

