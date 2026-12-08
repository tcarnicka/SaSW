const catalog = document.getElementById("catalog");
const cartCount = document.getElementById("cart-count");
const menu = document.querySelectorAll(".menu span");
const chatToggle = document.getElementById("chat-toggle");
const chatPanel = document.getElementById("chat-panel");
const chatClose = document.getElementById("chat-close");
const chat = document.getElementById("chat");
const form = document.getElementById("form");
const input = document.getElementById("question");
const send = document.getElementById("send");

let allPlants = [];
let kategorie = null;

/* košík */
const cartBtn = document.getElementById("cart-btn");
const cartPanel = document.getElementById("cart-panel");
const cartClose = document.getElementById("cart-close");
const cartItemsDiv = document.getElementById("cart-items");
const cartTotal = document.getElementById("cart-total");
const cartItems = {};

function fmt(n) {
  return n.toFixed(2).replace(".", ",");
}

function addToCart(nazov, cena) {
  if (!cartItems[nazov]) cartItems[nazov] = { cena: cena, qty: 0 };
  cartItems[nazov].qty += 1;
  renderCart();
}

function renderCart() {
  const names = Object.keys(cartItems);
  cartCount.textContent = names.reduce((sum, n) => sum + cartItems[n].qty, 0);
  cartItemsDiv.innerHTML = "";
  if (names.length === 0) {
    cartItemsDiv.innerHTML = '<p class="cart-empty">Košík je zatiaľ prázdny.</p>';
    cartTotal.classList.add("hidden");
    return;
  }
  let total = 0;
  for (const n of names) {
    const item = cartItems[n];
    total += item.cena * item.qty;
    const row = document.createElement("div");
    row.className = "cart-item";
    const nazov = document.createElement("span");
    nazov.className = "nazov";
    nazov.textContent = item.qty + "× " + n;
    const suma = document.createElement("span");
    suma.className = "suma";
    suma.textContent = fmt(item.cena * item.qty) + " €";
    const rm = document.createElement("button");
    rm.type = "button";
    rm.textContent = "×";
    rm.title = "Odstrániť z košíka";
    rm.addEventListener("click", () => {
      delete cartItems[n];
      renderCart();
    });
    row.append(nazov, suma, rm);
    cartItemsDiv.appendChild(row);
  }
  cartTotal.textContent = "Spolu: " + fmt(total) + " €";
  cartTotal.classList.remove("hidden");
}

cartBtn.addEventListener("click", () => {
  if (cartPanel.classList.contains("hidden")) renderCart();
  cartPanel.classList.toggle("hidden");
});

cartClose.addEventListener("click", () => cartPanel.classList.add("hidden"));

const wTeplota = document.getElementById("w-teplota");
const wSvetlo = document.getElementById("w-svetlo");
const wVyska = document.getElementById("w-vyska");
const wRun = document.getElementById("w-run");
const wReset = document.getElementById("w-reset");
const wResult = document.getElementById("w-result");
const chips = document.getElementById("chips");
const stav = document.getElementById("stav");

/* jednoduché SVG ilustrácie */
const POT = '<path d="M32 72 h36 l-5 22 h-26 z" fill="#c9764f"/><rect x="29" y="68" width="42" height="7" rx="3" fill="#b5663f"/>';

const ICONS = {
  "kaktus": '<svg viewBox="0 0 100 100">' + POT +
    '<rect x="42" y="26" width="16" height="44" rx="8" fill="#4a8f4f"/>' +
    '<path d="M42 50 q-16 -2 -14 -20" stroke="#4a8f4f" stroke-width="9" fill="none" stroke-linecap="round"/>' +
    '<path d="M58 44 q14 0 12 -14" stroke="#4a8f4f" stroke-width="9" fill="none" stroke-linecap="round"/>' +
    '<circle cx="50" cy="25" r="5" fill="#e26aa5"/></svg>',
  "sukulent": '<svg viewBox="0 0 100 100">' + POT +
    '<path d="M50 70 q-16 -22 0 -42 q16 20 0 42" fill="#5f9e63"/>' +
    '<path d="M48 70 q-24 -8 -22 -32 q22 6 22 32" fill="#7ab47c"/>' +
    '<path d="M52 70 q24 -8 22 -32 q-22 6 -22 32" fill="#7ab47c"/></svg>',
  "listová rastlina": '<svg viewBox="0 0 100 100">' + POT +
    '<path d="M50 70 V40" stroke="#3e7d44" stroke-width="3"/>' +
    '<path d="M50 56 Q26 54 24 30 Q48 30 50 52" fill="#3e7d44"/>' +
    '<path d="M50 56 Q74 54 76 30 Q52 30 50 52" fill="#55915a"/>' +
    '<path d="M50 44 Q50 18 50 16 Q66 24 50 44" fill="#2e5d34"/></svg>',
  "kvitnúca rastlina": '<svg viewBox="0 0 100 100">' + POT +
    '<path d="M50 70 V34" stroke="#3e7d44" stroke-width="3"/>' +
    '<path d="M50 70 Q32 62 30 44 Q48 48 50 66" fill="#55915a"/>' +
    '<ellipse cx="54" cy="30" rx="9" ry="16" fill="#f5f4ee" transform="rotate(14 54 30)"/>' +
    '<path d="M50 40 V24" stroke="#e0c04e" stroke-width="4" stroke-linecap="round"/></svg>',
  "popínavá rastlina": '<svg viewBox="0 0 100 100">' + POT +
    '<path d="M50 70 V42" stroke="#3e7d44" stroke-width="3"/>' +
    '<path d="M50 50 Q28 46 24 66" stroke="#55915a" stroke-width="3" fill="none"/>' +
    '<path d="M50 46 Q74 42 78 64" stroke="#55915a" stroke-width="3" fill="none"/>' +
    '<ellipse cx="24" cy="68" rx="5" ry="7" fill="#3e7d44"/>' +
    '<ellipse cx="78" cy="66" rx="5" ry="7" fill="#3e7d44"/>' +
    '<ellipse cx="50" cy="38" rx="6" ry="8" fill="#55915a"/></svg>',
  "papraď": '<svg viewBox="0 0 100 100">' + POT +
    '<path d="M50 70 Q50 44 50 26" stroke="#4a8f4f" stroke-width="4" fill="none" stroke-linecap="round"/>' +
    '<path d="M50 70 Q30 52 22 32" stroke="#5f9e63" stroke-width="4" fill="none" stroke-linecap="round"/>' +
    '<path d="M50 70 Q70 52 78 32" stroke="#5f9e63" stroke-width="4" fill="none" stroke-linecap="round"/>' +
    '<path d="M50 70 Q38 48 38 30" stroke="#7ab47c" stroke-width="3" fill="none" stroke-linecap="round"/>' +
    '<path d="M50 70 Q62 48 62 30" stroke="#7ab47c" stroke-width="3" fill="none" stroke-linecap="round"/></svg>',
  "kvetinac": '<svg viewBox="0 0 100 100"><path d="M26 40 h48 l-8 46 h-32 z" fill="#c9764f"/>' +
    '<rect x="22" y="32" width="56" height="11" rx="4" fill="#b5663f"/></svg>',
  "substrat": '<svg viewBox="0 0 100 100"><path d="M32 24 h36 v10 q10 10 10 30 q0 20 -28 20 q-28 0 -28 -20 q0 -20 10 -30 z" fill="#8a6b4f"/>' +
    '<rect x="34" y="50" width="32" height="16" rx="3" fill="#f0e9df"/>' +
    '<path d="M50 52 q-7 7 0 13 q7 -6 0 -13" fill="#4a8f4f"/></svg>',
  "hnojivo": '<svg viewBox="0 0 100 100"><rect x="44" y="16" width="12" height="8" fill="#2e5d34"/>' +
    '<rect x="40" y="24" width="20" height="9" fill="#3e7d44"/>' +
    '<path d="M36 33 h28 q5 20 5 37 q0 14 -19 14 q-19 0 -19 -14 q0 -17 5 -37 z" fill="#5f9e63"/>' +
    '<rect x="38" y="48" width="24" height="20" rx="3" fill="#f0f3ee"/></svg>',
};

/* ilustračné doplnky, nech má e-shop viac než jednu kategóriu */
const DOPLNKY = [
  { nazov: "Terakotový kvetináč", popis: "Klasický kvetináč s odtokovým otvorom a podmiskou, priemer 14 cm.",
    cena: 6.99, icon: "kvetinac", otazka: "Aký kvetináč a drenáž sú vhodné pre izbové rastliny?" },
  { nazov: "Substrát pre kaktusy a sukulenty", popis: "Priepustná zmes s pieskom a perlitom, balenie 5 l.",
    cena: 4.49, icon: "substrat", otazka: "Aký substrát potrebujú kaktusy a sukulenty?" },
  { nazov: "Univerzálne hnojivo", popis: "Tekuté hnojivo pre izbové rastliny, 500 ml.",
    cena: 5.99, icon: "hnojivo", otazka: "Ako často mám hnojiť izbové rastliny?" },
];

function price(plant) {
  return Math.round(plant.maxVyska * 0.25 + 4.75) - 0.01;
}

function baseCard(iconKey, nazov, cena, otazka) {
  const card = document.createElement("article");
  card.className = "card";
  card.innerHTML =
    '<div class="thumb">' + (ICONS[iconKey] || ICONS["listová rastlina"]) + "</div>" +
    "<h2></h2><div class='detail'></div>" +
    '<div class="buy"><div><span class="price">' + fmt(cena) + ' €</span><div class="stock">skladom</div></div>' +
    '<button class="add">Do košíka</button></div>' +
    '<button class="ask">Opýtať sa poradcu</button>';
  card.querySelector("h2").textContent = nazov;
  card.querySelector(".add").addEventListener("click", () => addToCart(nazov, cena));
  card.querySelector(".ask").addEventListener("click", () => {
    openChat();
    input.value = otazka;
    input.focus();
  });
  return card;
}

function plantCard(p, note) {
  const card = baseCard(p.typ, p.nazov, price(p),
    "Ako sa mám starať o rastlinu " + p.nazov + " (" + p.latinsky + ")?");
  card.querySelector(".detail").innerHTML =
    '<p class="latin"></p>' +
    "<div><span class='badge'></span><span class='badge'></span></div>" +
    '<ul class="params">' +
    "<li>svetlo: <strong>" + p.svetlo + "</strong></li>" +
    "<li>minimálna teplota: <strong>" + p.minTeplota + " °C</strong></li>" +
    "<li>výška až do: <strong>" + p.maxVyska + " cm</strong></li>" +
    "</ul>";
  card.querySelector(".latin").textContent = p.latinsky;
  const badges = card.querySelectorAll(".badge");
  badges[0].textContent = p.typ;
  badges[1].textContent = p.celad;
  if (note) {
    const div = document.createElement("div");
    div.className = "fit-note";
    div.textContent = note;
    card.querySelector(".detail").appendChild(div);
  }
  return card;
}

function accessoryCard(d) {
  const card = baseCard(d.icon, d.nazov, d.cena, d.otazka);
  card.querySelector(".detail").innerHTML = '<p class="popis"></p>';
  card.querySelector(".popis").textContent = d.popis;
  return card;
}

function render(filter) {
  catalog.innerHTML = "";
  if (filter === "doplnky") {
    DOPLNKY.forEach(d => catalog.appendChild(accessoryCard(d)));
    return;
  }
  let list = allPlants;
  if (filter === "kaktusy") {
    list = allPlants.filter(p => p.typ === "kaktus" || p.typ === "sukulent");
  }
  list.forEach(p => catalog.appendChild(plantCard(p)));
}

menu.forEach(tab => tab.addEventListener("click", () => {
  menu.forEach(t => t.classList.remove("active"));
  tab.classList.add("active");
  wResult.classList.add("hidden");
  wReset.classList.add("hidden");
  location.hash = tab.dataset.filter;
  render(tab.dataset.filter);
}));

async function loadCatalog() {
  const res = await fetch("/api/plants");
  const data = await res.json();
  allPlants = data.rastliny;
  kategorie = data.kategorie;

  for (const s of kategorie.svetlo) {
    const opt = document.createElement("option");
    opt.value = s;
    opt.textContent = s;
    wSvetlo.appendChild(opt);
  }
  for (const k of kategorie.vyska) {
    const opt = document.createElement("option");
    opt.value = k.do;
    opt.textContent = k.nazov + " (do " + k.do + " cm)";
    wVyska.appendChild(opt);
  }

  const start = location.hash.replace("#", "") || "vsetko";
  const tab = [...menu].find(t => t.dataset.filter === start) || menu[0];
  menu.forEach(t => t.classList.remove("active"));
  tab.classList.add("active");
  render(tab.dataset.filter);
}

loadCatalog();

/* sprievodca výberom – filtrovanie podľa kategórií z ontológie */
function tempCategory(t) {
  for (const k of kategorie.teplota) {
    if (t >= k.od && t < k.do) return k.nazov;
  }
  const last = kategorie.teplota[kategorie.teplota.length - 1];
  return t >= last.do ? last.nazov : null;
}

wRun.addEventListener("click", () => {
  const t = parseInt(wTeplota.value, 10);
  if (isNaN(t)) return;
  const svetlo = wSvetlo.value;
  const maxV = wVyska.value ? parseInt(wVyska.value, 10) : null;

  const fits = allPlants.filter(p =>
    p.minTeplota <= t &&
    (!svetlo || p.svetlo === svetlo) &&
    (maxV === null || p.maxVyska <= maxV)
  );

  catalog.innerHTML = "";
  for (const p of fits) {
    const note = "Vyhovuje: znesie teplotu od " + p.minTeplota + " °C (u teba " + t +
      " °C), potrebuje " + p.svetlo + ". Podľa ontológie: " +
      p.kategoriaTeplota + ", " + p.kategoriaVyska + ".";
    catalog.appendChild(plantCard(p, note));
  }

  const kat = tempCategory(t);
  wResult.textContent = fits.length
    ? "Tvojim podmienkam vyhovuje " + fits.length + " z " + allPlants.length +
      " rastlín." + (kat ? " Teplota " + t + " °C zodpovedá kategórii " + kat + " podľa ontológie." : "")
    : "Zadaným podmienkam nevyhovuje žiadna rastlina z ponuky. Skús zvýšiť teplotu alebo zmeniť svetlo.";
  wResult.classList.remove("hidden");
  wReset.classList.remove("hidden");
  menu.forEach(tb => tb.classList.remove("active"));
});

wReset.addEventListener("click", () => {
  wResult.classList.add("hidden");
  wReset.classList.add("hidden");
  menu.forEach(t => t.classList.remove("active"));
  menu[0].classList.add("active");
  location.hash = "vsetko";
  render("vsetko");
});

/* poradca (RAG chat) */
let stavLoaded = false;

function openChat() {
  chatPanel.classList.remove("hidden");
  chatToggle.style.display = "none";
  if (!stavLoaded) {
    stavLoaded = true;
    fetch("/api/stav").then(r => r.json()).then(s => {
      stav.textContent = "Index: " + s.kusky_spolu + " kúskov (" + s.kusky_pdf +
        " z " + s.pocet_pdf + " PDF, " + s.kusky_ontologia + " z ontológie), model " + s.chat_model;
    }).catch(() => {});
  }
}

/* pripravené demo otázky, posledná je zámerne mimo zdrojov */
const DEMO = [
  { q: "Aké svetlo potrebuje monstera a do akej čeľade patrí?" },
  { q: "Ako často mám v zime polievať kaktusy?" },
  { q: "Ako často mám hnojiť izbové rastliny?" },
  { q: "Napíš mi recept na palacinky.", off: true },
];

for (const d of DEMO) {
  const b = document.createElement("button");
  b.type = "button";
  b.textContent = d.off ? "mimo zdrojov: " + d.q : d.q;
  if (d.off) b.className = "off-topic";
  b.addEventListener("click", () => askQuestion(d.q));
  chips.appendChild(b);
}

chatToggle.addEventListener("click", () => {
  openChat();
  input.focus();
});

chatClose.addEventListener("click", () => {
  chatPanel.classList.add("hidden");
  chatToggle.style.display = "";
});

function addMessage(cls, text) {
  const div = document.createElement("div");
  div.className = "message " + cls;
  div.textContent = text;
  chat.appendChild(div);
  chat.scrollTop = chat.scrollHeight;
  return div;
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const question = input.value.trim();
  if (question) askQuestion(question);
});

async function askQuestion(question) {
  if (send.disabled) return;
  addMessage("user", question);
  input.value = "";
  send.disabled = true;
  const waiting = addMessage("bot waiting", "Hľadám v dokumentoch a generujem odpoveď...");

  try {
    const res = await fetch("/api/ask", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();

    waiting.classList.remove("waiting");
    waiting.textContent = data.answer;

    const details = document.createElement("details");
    const summary = document.createElement("summary");
    summary.textContent = "Zdroje (" + data.sources.length + ")";
    details.appendChild(summary);
    for (const s of data.sources) {
      const src = document.createElement("div");
      src.className = "source";
      const meta = document.createElement("div");
      meta.className = "meta";
      meta.textContent = s.source + (s.page ? ", str. " + s.page : "") +
        " (podobnosť " + s.score.toFixed(2) + ")";
      const text = document.createElement("div");
      text.textContent = s.text.length > 300 ? s.text.slice(0, 300) + "..." : s.text;
      src.appendChild(meta);
      src.appendChild(text);
      details.appendChild(src);
    }
    waiting.appendChild(details);
    chat.scrollTop = chat.scrollHeight;
  } catch (err) {
    waiting.classList.remove("waiting");
    waiting.textContent = "Chyba: " + err.message + " (beží Ollama a server?)";
  } finally {
    send.disabled = false;
    input.focus();
  }
}
