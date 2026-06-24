const { app, Tray, BrowserWindow, Menu, dialog } = require("electron");
const { spawn } = require("child_process");
const path = require("path");

let tray = null;
let win = null;
let backendProc = null;
let frontendProc = null;

async function waitForUrl(url, timeoutMs = 30000) {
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
    try { proc.kill("SIGTERM"); } catch {}
    setTimeout(() => { try { proc.kill("SIGKILL"); } catch {} }, 3000);
  }
}

function positionWindowAtTray() {
  const trayBounds = tray.getBounds();
  const winBounds = win.getBounds();
  const x = Math.round(trayBounds.x + trayBounds.width / 2 - winBounds.width / 2);
  // Place just below the tray icon
  const y = Math.round(trayBounds.y + trayBounds.height + 4);
  win.setPosition(x, y, false);
}

function toggleWindow() {
  if (win.isVisible()) {
    win.hide();
  } else {
    positionWindowAtTray();
    win.show();
    win.focus();
  }
}

app.on("window-all-closed", (e) => e.preventDefault());
app.on("before-quit", killAll);

app.whenReady().then(async () => {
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
    dialog.showErrorBox("Startup Error", "Backend failed to start within 30s.\nCheck the Python venv in backend/.");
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
    dialog.showErrorBox("Startup Error", "Frontend failed to start within 30s.\nCheck that npm deps are installed in frontend/.");
    killAll();
    app.exit(1);
    return;
  }

  // --- Create window ---
  win = new BrowserWindow({
    width: 420,
    height: 680,
    show: false,
    frame: false,
    resizable: false,
    movable: false,
    skipTaskbar: true,
    backgroundColor: "#09090B",
    webPreferences: {
      preload: path.join(__dirname, "preload.js"),
      contextIsolation: true,
    },
  });

  win.loadURL("http://localhost:3000");

  // Hide when focus is lost (unless devtools are open)
  win.on("blur", () => {
    if (!win.webContents.isDevToolsFocused()) {
      win.hide();
    }
  });

  // --- Create tray ---
  const iconPath = path.join(__dirname, "icon.png");
  tray = new Tray(iconPath);
  tray.setToolTip("Internship Tracker");

  const contextMenu = Menu.buildFromTemplate([
    { label: "Open Tracker", click: () => toggleWindow() },
    { type: "separator" },
    {
      label: "Quit",
      click: () => {
        killAll();
        app.quit();
      },
    },
  ]);

  tray.on("click", () => toggleWindow());
  tray.on("right-click", () => tray.popUpContextMenu(contextMenu));
});
