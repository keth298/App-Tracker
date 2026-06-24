const { app, Tray, BrowserWindow, Menu, dialog, nativeImage } = require("electron");
const { spawn } = require("child_process");
const path = require("path");

let tray = null;
let win = null;
let backendProc = null;
let frontendProc = null;
let ignoreNextBlur = false;
let blurTimer = null;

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
  const y = Math.round(trayBounds.y + trayBounds.height + 4);
  win.setPosition(x, y, false);
}

function showWindow() {
  positionWindowAtTray();
  win.show();
  win.focus();
}

function toggleWindow() {
  if (win.isVisible()) {
    win.hide();
  } else {
    // Ignore the blur that fires when the menu bar captures focus on tray click
    ignoreNextBlur = true;
    if (blurTimer) clearTimeout(blurTimer);
    blurTimer = setTimeout(() => { ignoreNextBlur = false; }, 600);
    showWindow();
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
    dialog.showErrorBox(
      "Startup Error",
      "Backend failed to start within 30s.\nCheck the Python venv in backend/."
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
      "Frontend failed to start within 30s.\nRun: cd frontend && npm install"
    );
    killAll();
    app.exit(1);
    return;
  }

  // Give webpack time to finish its first compile before the window loads
  await new Promise((r) => setTimeout(r, 2000));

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

  // One reload after the first compile settles (eliminates stale manifest)
  win.webContents.once("did-finish-load", () => {
    setTimeout(() => {
      if (win && !win.isDestroyed()) win.webContents.reload();
    }, 1200);
  });

  // Hide on blur — suppressed when the blur is from a tray click
  win.on("blur", () => {
    if (ignoreNextBlur) return;
    if (!win.webContents.isDevToolsFocused()) {
      win.hide();
    }
  });

  // Escape closes the popup
  win.webContents.on("before-input-event", (_e, input) => {
    if (input.key === "Escape" && input.type === "keyDown") win.hide();
  });

  // --- Create tray ---
  const iconPath = path.join(__dirname, "icon.png");
  const iconImg = nativeImage.createFromPath(iconPath);
  iconImg.setTemplateImage(true); // macOS auto-inverts for dark/light menu bar
  tray = new Tray(iconImg);
  tray.setToolTip("Internship Tracker");

  const contextMenu = Menu.buildFromTemplate([
    { label: "Open Tracker", click: () => showWindow() },
    { type: "separator" },
    { label: "Quit", click: () => { killAll(); app.quit(); } },
  ]);

  tray.on("click", () => toggleWindow());
  tray.on("right-click", () => tray.popUpContextMenu(contextMenu));
});
