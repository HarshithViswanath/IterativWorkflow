const $ = (id) => document.getElementById(id);
const form = $("form"),
  topic = $("topic"),
  go = $("go"),
  status = $("status");
const result = $("result"),
  historyEl = $("history");
let opener = null;

function closeSheet() {
  result.dataset.open = "false";
  if (opener) opener.focus();
}

function show(d) {
  $("rmeta").textContent =
    `${d.is_approved ? "Approved" : "Not approved"} after ${d.attempt} attempt${d.attempt > 1 ? "s" : ""}`;
  $("draft").textContent = d.draft;
  historyEl.replaceChildren();
  d.history.forEach((h) => {
    const det = document.createElement("details");
    const sum = document.createElement("summary");
    sum.textContent = `Attempt ${h.attempt}: ${h.approved ? "Approved" : "Rejected"}`;
    const p = document.createElement("p");
    p.textContent = h.feedback;
    det.append(sum, p);
    historyEl.append(det);
  });
  opener = go;
  result.dataset.open = "true";
  $("copy").focus();
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  go.disabled = true;
  go.textContent = "Writing…";
  status.className = "status";
  status.textContent = "Drafting and reviewing, this can take a minute…";
  try {
    const res = await fetch("/api/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ topic: topic.value }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Request failed");
    status.textContent = "";
    show(data);
  } catch (err) {
    status.className = "status err";
    status.textContent = err.message;
  } finally {
    go.disabled = false;
    go.textContent = "Generate";
  }
});

$("copy").addEventListener("click", async () => {
  try {
    await navigator.clipboard.writeText($("draft").textContent);
    $("copy").textContent = "Copied";
    setTimeout(() => ($("copy").textContent = "Copy post"), 1500);
  } catch {
    /* clipboard blocked */
  }
});
$("close").addEventListener("click", closeSheet);
result.addEventListener("click", (e) => {
  if (e.target === result) closeSheet();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeSheet();
});

// autoplay attribute alone is unreliable
const v = document.querySelector("video.sky");
v.muted = true;
const play = () => {
  if (v.paused) v.play().catch(() => {});
};
play();
v.addEventListener("canplay", play);
document.addEventListener("visibilitychange", () => {
  if (!document.hidden) play();
});
["pointerdown", "touchstart", "scroll"].forEach((t) =>
  window.addEventListener(t, play, { once: true, passive: true }),
);
