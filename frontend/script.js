const API = (path) => `http://127.0.0.1:5000${path}`;
let token = null;
let generated = [];

function setStatus(msg) {
  document.getElementById("authStatus").textContent = msg || "";
}

async function register() {
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const res = await fetch(API("/api/auth/register"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });
  const data = await res.json();
  if (res.ok) { token = data.token; setStatus("Registered ✓"); }
  else setStatus(data.error || "Registration failed");
}

async function login() {
  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const res = await fetch(API("/api/auth/login"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ email, password })
  });
  const data = await res.json();
  if (res.ok) { token = data.token; setStatus("Logged in ✓"); }
  else setStatus(data.error || "Login failed");
}

function renderCards(cards, containerId) {
  const wrap = document.getElementById(containerId);
  wrap.innerHTML = "";
  cards.forEach(c => {
    const div = document.createElement("div");
    div.className = "card";
    div.innerHTML = `
      <div class="card-inner">
        <div class="face front">${escapeHtml(c.question || c.q)}</div>
        <div class="face back">${escapeHtml(c.answer || c.a || "Flip me!")}</div>
      </div>`;
    wrap.appendChild(div);
  });
}

function escapeHtml(s){return (s||"").replace(/[&<>]/g,m=>({ "&":"&amp;","<":"&lt;",">":"&gt;" }[m]))}

async function generate() {
  const notes = document.getElementById("notes").value;
  const res = await fetch(API("/api/flashcards/generate"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ notes })
  });
  const data = await res.json();
  if (!res.ok) { alert(data.error || "Failed to generate"); return; }
  generated = (data.cards || []).map(x => ({question: x.question || x.q, answer: x.answer || x.a}));
  renderCards(generated, "cards");
}

async function saveCards() {
  if (!token) { alert("Please login first."); return; }
  if (!generated.length) { alert("Generate some cards first."); return; }
  const res = await fetch(API("/api/flashcards/save"), {
    method: "POST",
    headers: { "Content-Type": "application/json", "Authorization": "Bearer " + token },
    body: JSON.stringify({ cards: generated })
  });
  const data = await res.json();
  if (!res.ok) { alert(data.error || "Failed to save"); return; }
  alert("Saved " + data.count + " cards ✓");
}

async function loadSaved() {
  if (!token) { alert("Please login first."); return; }
  const res = await fetch(API("/api/flashcards/list"), {
    headers: { "Authorization": "Bearer " + token }
  });
  const data = await res.json();
  if (!res.ok) { alert(data.error || "Failed to load"); return; }
  renderCards(data.cards || [], "saved");
}
