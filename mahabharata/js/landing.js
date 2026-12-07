import { EPISODES } from "./episodes.js?v=ep24-20261102";

const ARCS = [
  { id: "all", label: "All Episodes", min: 1, max: 999 },
  { id: "exile", label: "I. Youth & Exile", subtitle: "Ādi & Vana Parvas · Ep 01–07", min: 1, max: 7 },
  { id: "gita", label: "II. Embassy & Gītā", subtitle: "Udyoga & Bhīṣma Parvas · Ep 08–09", min: 8, max: 9 },
  { id: "war", label: "III. Kurukṣetra War", subtitle: "The Eighteen Days · Ep 10–21", min: 10, max: 21 },
  { id: "aftermath", label: "IV. Aftermath & Rājadharma", subtitle: "Strī & Śānti Parvas · Ep 22–24+", min: 22, max: 999 },
];

const CAST_LABELS = {
  krishna: { name: "Kṛṣṇa", role: "Charioteer & Guide" },
  yudhishthira: { name: "Yudhiṣṭhira", role: "Eldest Pāṇḍava · Dharmarāja" },
  arjuna: { name: "Arjuna", role: "Master Archer · Gāṇḍīva" },
  bhima: { name: "Bhīma", role: "Mace Warrior · Vāyu's Son" },
  nakula_sahadeva: { name: "Nakula & Sahadeva", role: "The Twin Princes" },
  bhishma: { name: "Bhīṣma", role: "Grandsire of the Kurus" },
  pandavas: { name: "The Five Pāṇḍavas", role: "Group Lock · Five Brothers" },
};

function getWatched() {
  try {
    return new Set(JSON.parse(localStorage.getItem("mb_watched_v1") || "[]"));
  } catch {
    return new Set();
  }
}

function getLastEp() {
  try {
    return localStorage.getItem("mb_last_ep_v1") || "";
  } catch {
    return "";
  }
}

const watched = getWatched();
const lastEp = getLastEp();
const liveEps = EPISODES.filter((e) => e.status === "live" && e.play);

// Update Hero Continue CTA & Progress line
const heroBtn = document.getElementById("hero-play-btn");
const progEl = document.getElementById("watch-progress");
if (watched.size > 0 || lastEp) {
  const nextUnwatched = liveEps.find((e) => !watched.has(e.id));
  const target = (lastEp && liveEps.find((e) => e.id === lastEp)) || nextUnwatched || liveEps[0];
  if (heroBtn && target) {
    heroBtn.href = `${target.play}&auto=1`;
    heroBtn.textContent = `Continue Ep ${target.id} — ${target.title}`;
  }
  if (progEl) {
    progEl.textContent = `${watched.size} of ${liveEps.length} episodes watched on this device`;
  }
} else if (progEl) {
  progEl.textContent = `${liveEps.length} episodes · ~38 min total runtime · Grok Orion narration + classical Hindustani ragas`;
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
  const arcsToShow = activeArc === "all" ? ARCS.filter((a) => a.id !== "all") : ARCS.filter((a) => a.id === activeArc);
  gridHost.innerHTML = arcsToShow
    .map((arc) => {
      const eps = EPISODES.filter((e) => {
        const n = Number(e.id);
        return n >= arc.min && n <= arc.max;
      });
      if (!eps.length) return "";
      return `<div class="arc-group">
        <div class="arc-header">
          <h3>${arc.label}</h3>
          <span>${arc.subtitle}</span>
        </div>
        <div class="ep-grid">${eps.map(cardHtml).join("")}</div>
      </div>`;
    })
    .join("");
}

function renderFilters() {
  if (!filterHost) return;
  filterHost.innerHTML = ARCS.map(
    (a) => `<button type="button" class="arc-pill${a.id === activeArc ? " active" : ""}" data-arc="${a.id}" role="tab" aria-selected="${a.id === activeArc}">${a.label}</button>`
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

// Populate Canonical Cast & Locks Gallery from config/locks.json
const castHost = document.getElementById("cast-gallery");
if (castHost) {
  fetch("config/locks.json")
    .then((r) => (r.ok ? r.json() : null))
    .then((cfg) => {
      if (!cfg?.locks) return;
      const entries = Object.entries(cfg.locks).filter(([k]) => !k.endsWith("-master"));
      castHost.innerHTML = entries
        .map(([key, meta]) => {
          const info = CAST_LABELS[key] || { name: key, role: meta.note || "Canonical lock" };
          const src = `episodes/${meta.source}/stills/_locks/${meta.file}`;
          return `<div class="cast-card">
            <div class="cast-img-wrap"><img src="${src}" alt="${info.name}" loading="lazy" decoding="async" /></div>
            <div class="cast-meta">
              <strong>${info.name}</strong>
              <span>${info.role}</span>
            </div>
          </div>`;
        })
        .join("");
    })
    .catch(() => {});
}
