import { EPISODES } from "./episodes.js?v=mp01-live-20261103";

const CHARITRAS = [
  { id: "all", label: "All 13 Episodes", min: 1, max: 99 },
  { id: "prathama", label: "I. Prathama Charitra · Mahākālī", subtitle: "Frame Story & Cosmic Sleep · Ch. 1 (Ep 01–02)", min: 1, max: 2 },
  { id: "madhyama", label: "II. Madhyama Charitra · Mahālakṣmī", subtitle: "Mahiṣāsuramardinī · Ch. 2–4 (Ep 03–06)", min: 3, max: 6 },
  { id: "uttama", label: "III. Uttama Charitra · Mahāsarasvatī", subtitle: "Śumbha, Niśumbha & The Promise · Ch. 5–13 (Ep 07–13)", min: 7, max: 13 },
];

const UNLOCKED_CAST = [
  { name: "Sage Mārkaṇḍeya", role: "Narrator of the Purāṇa", img: "episodes/01-king-and-merchant/stills/_locks/markandeya.jpg" },
  { name: "Sage Medhas", role: "Forest Hermitage Teacher", img: "episodes/01-king-and-merchant/stills/_locks/medhas.jpg" },
  { name: "King Suratha", role: "Exiled King of the Chaitras", img: "episodes/01-king-and-merchant/stills/_locks/suratha.jpg" },
  { name: "Samādhi", role: "Gentle Merchant Seeker", img: "episodes/01-king-and-merchant/stills/_locks/samadhi.jpg" },
];

function getWatched() {
  try { return new Set(JSON.parse(localStorage.getItem("mp_watched_v1") || "[]")); }
  catch { return new Set(); }
}

const watched = getWatched();
const liveEps = EPISODES.filter((ep) => ep.status === "live" && ep.play);

// Hero: show poster + Play/Continue once at least one episode is live.
const firstLive = liveEps[0];
const heroPlay = document.getElementById("hero-play");
const heroPoster = document.getElementById("hero-poster");
const progEl = document.getElementById("watch-progress");
if (firstLive) {
  const nextUnwatched = liveEps.find((e) => !watched.has(e.id)) || firstLive;
  if (heroPlay) {
    heroPlay.href = `${nextUnwatched.play}&auto=1`;
    heroPlay.textContent = watched.size > 0
      ? `Continue Ep ${nextUnwatched.id} — ${nextUnwatched.title}`
      : `Play Episode ${firstLive.id} — ${firstLive.title}`;
    heroPlay.hidden = false;
  }
  if (heroPoster) {
    heroPoster.href = `${firstLive.play}&auto=1`;
    const img = heroPoster.querySelector("img");
    if (img) img.src = `episodes/${firstLive.id}-${firstLive.slug}/stills/poster.jpg`;
    heroPoster.hidden = false;
  }
  if (progEl) {
    progEl.textContent = watched.size > 0
      ? `${watched.size} of ${liveEps.length} live episodes watched · ${EPISODES.length} planned across the Three Charitras`
      : `${liveEps.length} episode live · ${EPISODES.length}-episode Devī Māhātmyam arc · Orion narration + Hindustani ragas`;
  }
} else {
  const soon = document.getElementById("hero-soon");
  if (soon) soon.hidden = false;
}

let activeArc = "all";
const filterHost = document.getElementById("arc-filters");
const gridHost = document.getElementById("ep-grid");

function cardHtml(ep) {
  const live = ep.status === "live" && ep.play;
  const isWatched = watched.has(ep.id);
  const base = `episodes/${ep.id}-${ep.slug}/stills/`;
  const tag = live ? "a" : "div";
  const href = live ? ` href="${ep.play}${ep.play.includes("?") ? "&" : "?"}auto=1" aria-label="Play Episode ${ep.id}: ${ep.title}"` : "";
  return `<${tag} class="ep-card${live ? "" : " planned"}${isWatched ? " watched" : ""}"${href}>
    <div class="ep-thumb">
      <picture>
        <source type="image/webp" srcset="${base}thumb@2x.webp 1280w" sizes="(max-width: 640px) 100vw, 420px" />
        <img src="${base}thumb.jpg" srcset="${base}thumb.jpg 640w, ${base}thumb@2x.jpg 1280w"
             sizes="(max-width: 640px) 100vw, 420px" alt="" loading="lazy" decoding="async" width="1280" height="720"
             onerror="this.closest('.ep-thumb').classList.add('no-img')" />
      </picture>
      <span class="ep-thumb-num">EP ${ep.id}</span>
      ${isWatched ? `<span class="ep-thumb-watched">✓ Watched</span>` : ""}
      ${ep.duration ? `<span class="ep-thumb-dur">${ep.duration}</span>` : ""}
      ${live
        ? `<span class="ep-play" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg></span>`
        : `<span class="ep-soon">Coming soon</span>`}
    </div>
    <div class="ep-body">
      <h2>${ep.title}</h2>
      <p class="ep-sanskrit">${ep.sanskrit || ""}</p>
      <p class="ep-meta">${ep.chapter}</p>
      <p class="ep-blurb">${ep.blurb}</p>
    </div>
  </${tag}>`;
}

function renderEpisodes() {
  if (!gridHost) return;
  const groups = activeArc === "all" ? CHARITRAS.filter((c) => c.id !== "all") : CHARITRAS.filter((c) => c.id === activeArc);
  gridHost.innerHTML = groups
    .map((c) => {
      const eps = EPISODES.filter((e) => {
        const n = Number(e.id);
        return n >= c.min && n <= c.max;
      });
      if (!eps.length) return "";
      return `<div class="arc-group">
        <div class="arc-header">
          <h3>${c.label}</h3>
          <span>${c.subtitle}</span>
        </div>
        <div class="ep-grid">${eps.map(cardHtml).join("")}</div>
      </div>`;
    })
    .join("");
}

function renderFilters() {
  if (!filterHost) return;
  filterHost.innerHTML = CHARITRAS.map(
    (c) => `<button type="button" class="arc-pill${c.id === activeArc ? " active" : ""}" data-arc="${c.id}" role="tab" aria-selected="${c.id === activeArc}">${c.label}</button>`
  ).join("");
  filterHost.querySelectorAll(".arc-pill").forEach((btn) => {
    btn.addEventListener("click", () => {
      activeArc = btn.dataset.arc;
      renderFilters();
      renderEpisodes();
    });
  });
}

renderFilters();
renderEpisodes();

const castHost = document.getElementById("cast-gallery");
if (castHost) {
  castHost.innerHTML = UNLOCKED_CAST.map(
    (c) => `<div class="cast-card">
      <div class="cast-img-wrap"><img src="${c.img}" alt="${c.name}" loading="lazy" decoding="async" /></div>
      <div class="cast-meta"><strong>${c.name}</strong><span>${c.role}</span></div>
    </div>`
  ).join("");
}
