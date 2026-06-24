const { app, dialog, Menu } = require("electron");
const { menubar } = require("menubar");
const { spawn } = require("child_process");
const path = require("path");

let backendProc = null;
let frontendProc = null;

// Poll url until it responds 200 or timeout expires.
async function waitForUrl(url, timeoutMs = 15000) {
  const deadline = Date.now() + timeoutMs;
  while (Date.now() < deadline) {
    try {
      const res = await fetch(url, { signal: AbortSignal.timeout(2000) });
      if (res.ok) return true;
    } catch {}
    await new Promise((r) => setTimeout(r, 500));
  }
  return false;
}

function killAll() {
  for (const proc of [backendProc, frontendProc]) {
    if (!proc) continue;
    try {
      proc.kill("SIGTERM");
    } catch {}
    setTimeout(() => {
      try {
        proc.kill("SIGKILL");
      } catch {}
    }, 3000);
  }
}

// Prevent the app from quitting when the popup window closes.
app.on("window-all-closed", (e) => e.preventDefault());
app.on("before-quit", killAll);

app.whenReady().then(async () => {
  // No dock icon — lives only in the menu bar.
  if (app.dock) app.dock.hide();

  // --- Start backend ---
  backendProc = spawn(
    "bash",
    ["-lc", "source venv/bin/activate && uvicorn app.main:app --port 8000"],
    { cwd: path.join(__dirname, "..", "backend") }
  );
  backendProc.stderr.on("data", (d) => process.stderr.write(d));

  const backendOk = await waitForUrl("http://localhost:8000/health");
  if (!backendOk) {
    dialog.showErrorBox(
      "Startup Error",
      "Backend failed to start within 15 seconds.\nCheck that the Python venv is set up in backend/."
    );
    killAll();
    app.exit(1);
    return;
  }

  // --- Start frontend ---
  frontendProc = spawn("npm", ["run", "dev"], {
    cwd: path.join(__dirname, "..", "frontend"),
    shell: true,
  });
  frontendProc.stderr.on("data", (d) => process.stderr.write(d));

  const frontendOk = await waitForUrl("http://localhost:3000");
  if (!frontendOk) {
    dialog.showErrorBox(
      "Startup Error",
      "Frontend failed to start within 15 seconds.\nCheck that frontend deps are installed (npm install)."
    );
    killAll();
    app.exit(1);
    return;
  }

  // --- Create menu bar app ---
  const mb = menubar({
    index: "http://localhost:3000",
    icon: path.join(__dirname, "icon.png"),
    browserWindow: {
      width: 420,
      height: 680,
      backgroundColor: "#09090B",
      resizable: false,
      webPreferences: {
        preload: path.join(__dirname, "preload.js"),
        contextIsolation: true,
      },
    },
  });

  mb.on("ready", () => {
    const contextMenu = Menu.buildFromTemplate([
      {
        label: "Quit Internship Tracker",
        click: () => {
          killAll();
          app.quit();
        },
      },
    ]);
    mb.tray.on("right-click", () => mb.tray.popUpContextMenu(contextMenu));
  });
});
