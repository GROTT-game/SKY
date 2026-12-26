const $ = (id) => document.getElementById(id);

function setDate() {
  const now = new Date();
  $("dateLabel").textContent = now.toLocaleDateString(undefined, {
    weekday: "short", month: "short", day: "numeric", year: "numeric"
  }).toUpperCase();
}

async function loadStatus() {
  try {
    const response = await fetch("/api/health", { cache: "no-store" });
    if (!response.ok) throw new Error("Service unavailable");
    const result = await response.json();
    $("coreStatus").textContent = result.ok ? "Online" : "Offline";
    $("sideStatus").textContent = result.ok ? "ONLINE" : "OFFLINE";
  } catch {
    $("coreStatus").textContent = "Offline";
    $("sideStatus").textContent = "OFFLINE";
  }
}

async function loadSettings() {
  try {
    const response = await fetch("/api/settings", { cache: "no-store" });
    if (!response.ok) throw new Error("Could not load settings");
    const settings = await response.json();
    $("assistantName").value = settings.assistant_name || "SKY";
    $("themeSelect").value = settings.theme || "midnight";
    document.body.classList.toggle("light", settings.theme === "light");
  } catch {
    $("formMessage").textContent = "Settings could not be loaded.";
  }
}

$("settingsForm").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("formMessage").textContent = "Saving…";
  try {
    const response = await fetch("/api/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        assistant_name: $("assistantName").value,
        theme: $("themeSelect").value
      })
    });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Save failed");
    document.body.classList.toggle("light", result.settings.theme === "light");
    $("formMessage").textContent = "Settings saved on this PC.";
    document.title = result.settings.assistant_name + " — Command Center";
  } catch (error) {
    $("formMessage").textContent = error.message;
  }
});

document.querySelectorAll(".nav-link").forEach((link) => {
  link.addEventListener("click", () => {
    document.querySelectorAll(".nav-link").forEach((item) => item.classList.remove("active"));
    link.classList.add("active");
  });
});

setDate();
loadStatus();
loadSettings();
if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {}));
}
