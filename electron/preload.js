const { contextBridge } = require("electron");

// Expose platform info; extend later if IPC needed.
contextBridge.exposeInMainWorld("electronAPI", {
  platform: process.platform,
});
