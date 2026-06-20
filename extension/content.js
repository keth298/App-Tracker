// Content script: listens for autofill messages from popup
chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.type === "autofill") {
    autofill(msg.profile, msg.board);
    sendResponse({ done: true });
  }
});

function autofill(profile, board) {
  function fill(selector, value) {
    if (!value) return;
    const el = document.querySelector(selector);
    if (!el) return;
    el.value = value;
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
  }

  if (board === "greenhouse") {
    fill("#first_name", profile.name?.split(" ")[0]);
    fill("#last_name", profile.name?.split(" ").slice(1).join(" "));
    fill("#email", profile.email);
    fill("#phone", profile.phone);
  } else if (board === "lever") {
    fill("input[name='name']", profile.name);
    fill("input[name='email']", profile.email);
    fill("input[name='phone']", profile.phone);
  } else if (board === "ashby") {
    fill("input[autocomplete='given-name']", profile.name?.split(" ")[0]);
    fill("input[autocomplete='family-name']", profile.name?.split(" ").slice(1).join(" "));
    fill("input[autocomplete='email']", profile.email);
    fill("input[autocomplete='tel']", profile.phone);
  }
}
