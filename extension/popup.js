const API = "http://localhost:8000";

const $ = (id) => document.getElementById(id);

function showStatus(msg, type = "info") {
  const el = $("status-msg");
  el.textContent = msg;
  el.className = `status ${type}`;
  el.classList.remove("hidden");
  setTimeout(() => el.classList.add("hidden"), 4000);
}

async function getCurrentTab() {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  return tab;
}

function detectBoard(url) {
  if (!url) return null;
  if (url.includes("greenhouse.io") || url.includes("boards.greenhouse")) return "greenhouse";
  if (url.includes("lever.co")) return "lever";
  if (url.includes("ashbyhq.com") || url.includes("jobs.ashbyhq")) return "ashby";
  if (url.includes("myworkdayjobs.com") || url.includes("workday")) return "workday";
  return null;
}

async function saveUrl(url) {
  const board = detectBoard(url);
  if (!board) {
    showStatus("Unsupported board. Greenhouse, Lever, and Ashby work best.", "err");
    return;
  }
  const btn = $("btn-save");
  btn.disabled = true;
  btn.textContent = "Saving...";
  try {
    const res = await fetch(`${API}/scrape/posting`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url }),
    });
    const data = await res.json();
    if (data.status === "saved") {
      showStatus(`Saved: ${data.application.company} — ${data.application.role}`, "ok");
    } else if (data.status === "exists") {
      showStatus("Already tracked.", "info");
    } else if (data.error) {
      showStatus(`Error: ${data.error}`, "err");
    }
  } catch (e) {
    showStatus("Cannot reach backend. Is it running on port 8000?", "err");
  } finally {
    btn.disabled = false;
    btn.textContent = "Save This Posting";
  }
}

async function init() {
  const tab = await getCurrentTab();
  const url = tab?.url || "";
  const board = detectBoard(url);

  const detection = $("detection");
  if (board) {
    detection.textContent = `Detected: ${board.charAt(0).toUpperCase() + board.slice(1)}`;
    $("url-input").value = url;
    if (board === "greenhouse" || board === "lever") {
      $("autofill-section").style.display = "";
    }
  } else {
    detection.textContent = "No supported job board detected on this page.";
  }

  $("btn-save").addEventListener("click", () => saveUrl(url));

  $("btn-save-url").addEventListener("click", () => {
    const u = $("url-input").value.trim();
    if (!u) return showStatus("Enter a URL first.", "err");
    saveUrl(u);
  });

  $("btn-fill").addEventListener("click", async () => {
    const tab = await getCurrentTab();
    try {
      const profile = await fetch(`${API}/profile`).then((r) => r.json());
      await chrome.scripting.executeScript({
        target: { tabId: tab.id },
        func: autofillForm,
        args: [profile, board],
      });
      showStatus("Autofill injected.", "ok");
    } catch (e) {
      showStatus("Autofill failed: " + e.message, "err");
    }
  });
}

function autofillForm(profile, board) {
  function fill(selector, value) {
    if (!value) return;
    const el = document.querySelector(selector);
    if (!el) return;
    const nativeInputValueSetter = Object.getOwnPropertyDescriptor(
      window.HTMLInputElement.prototype, "value"
    )?.set;
    if (nativeInputValueSetter) {
      nativeInputValueSetter.call(el, value);
      el.dispatchEvent(new Event("input", { bubbles: true }));
      el.dispatchEvent(new Event("change", { bubbles: true }));
    } else {
      el.value = value;
      el.dispatchEvent(new Event("change", { bubbles: true }));
    }
  }

  if (board === "greenhouse") {
    fill("#first_name", profile.name?.split(" ")[0]);
    fill("#last_name", profile.name?.split(" ").slice(1).join(" "));
    fill("#email", profile.email);
    fill("#phone", profile.phone);
    fill("#resume_text", profile.experience);
  } else if (board === "lever") {
    fill("input[name='name']", profile.name);
    fill("input[name='email']", profile.email);
    fill("input[name='phone']", profile.phone);
    fill("input[name='org']", "");
    fill("textarea[name='comments']", "");
  }
}

init();
