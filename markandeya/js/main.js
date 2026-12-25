/**
 * Mārkaṇḍeya Purāṇa player — cinematic plate theater (forked from mahabharata/js/main.js).
 * Painterly Imagine plates + Ken Burns / crossfade; voice + raga underscore (tanpura; episode raga).
 * Loads episode from ?ep=01 … ?ep=24
 */
const EP_LOADERS = {
  "01": () => import("../episodes/01-king-and-merchant/script.js"),
  "02": () => import("../episodes/02-madhu-kaitabha/script.js"),
  "03": () => import("../episodes/03-light-of-the-gods/script.js"),
  "04": () => import("../episodes/04-mahishas-generals/script.js"),
  "05": () => import("../episodes/05-mahishasuramardini/script.js"),
};

const _epParam = String(new URLSearchParams(location.search).get("ep") || "01").replace(/\D/g, "") || "01";
const EP_ID = _epParam.padStart(2, "0");
const _loader = EP_LOADERS[EP_ID];
if (!_loader) {
  console.error(`Mārkaṇḍeya Purāṇa: unknown episode ${EP_ID} — check js/main.js EP_LOADERS`);
}
const { EPISODE } = await (_loader || EP_LOADERS["01"])();

// ── DOM ────────────────────────────────────────────────────────
const host = document.getElementById("canvas-host");
const whoEl = document.getElementById("who");
const lineEl = document.getElementById("line");
const dialogueEl = document.getElementById("dialogue");
const fillEl = document.getElementById("progress-fill");
const timeEl = document.getElementById("time-readout");
const trackEl = document.getElementById("progress-track");
const btnPlay = document.getElementById("btn-play");
const btnRestart = document.getElementById("btn-restart");
const btnMute = document.getElementById("btn-mute");
const btnVoice = document.getElementById("btn-voice");
const btnReplay = document.getElementById("btn-replay");
const loader = document.getElementById("loader");
const endCard = document.getElementById("end-card");
const epTitle = document.getElementById("ep-title");
const epSub = document.getElementById("ep-sub");

epTitle.textContent = EPISODE.title;
epSub.textContent = `${EPISODE.subtitle} · cinematic plates`;
document.title = `Mārkaṇḍeya Purāṇa · ${EPISODE.title} — Pixelloid`;
const loaderP = loader?.querySelector("p");
if (loaderP) loaderP.textContent = "Loading the episode…";

// End card from episode metadata
const endMeta = EPISODE.end || {};
const endH2 = endCard?.querySelector("h2");
const endP = endCard?.querySelector(".end-card-inner > p");
const endActions = endCard?.querySelector(".end-actions");
if (endH2) endH2.textContent = endMeta.title || `End of Episode ${EPISODE.id}`;
if (endP) endP.textContent = endMeta.line || "";
if (endActions && endMeta.next) {
  let nextA = endActions.querySelector("a.btn-next");
  if (!nextA) {
    nextA = document.createElement("a");
    nextA.className = "btn btn-ghost btn-next";
    endActions.appendChild(nextA);
  }
  nextA.href = endMeta.next;
  nextA.textContent = endMeta.nextLabel || "Next episode";
}

const TOTAL = EPISODE.totalSec;

// ── Narration — deep Indian-English male (browser TTS) ─────────
/**
 * Kathavachak — Grok TTS pre-rendered MP3s only (no browser voice when clip exists).
 * Browser speechSynthesis is last-resort fallback only if the file 404s.
 */
class Kathavachak {
  constructor() {
    this.on = true;
    this._token = 0;
    this._audio = null;
    this._fallbackVoice = null;
    // Relative to play.html in markandeya/
    this.base = EPISODE.voice?.base || "episodes/01-king-and-merchant/audio/";
    this.cacheTag = EPISODE.voice?.cache || "nofeather1";
    if (typeof speechSynthesis !== "undefined") {
      speechSynthesis.getVoices();
      speechSynthesis.addEventListener("voiceschanged", () => this._pickFallback());
      setTimeout(() => this._pickFallback(), 300);
    }
  }

  _pickFallback() {
    if (typeof speechSynthesis === "undefined") return;
    const all = speechSynthesis.getVoices();
    this._fallbackVoice =
      all.find((v) => /en-in|ravi|india/i.test(`${v.lang} ${v.name}`)) ||
      all.find((v) => /male/i.test(v.name) && /^en/i.test(v.lang)) ||
      all.find((v) => /^en/i.test(v.lang));
  }

  stop() {
    this._token++;
    // Always kill browser TTS first so it cannot overlap Grok clips
    try {
      speechSynthesis?.cancel();
    } catch {
      /* ok */
    }
    if (this._audio) {
      try {
        this._audio.onended = null;
        this._audio.onerror = null;
        this._audio.pause();
        this._audio.removeAttribute("src");
        this._audio.load();
      } catch {
        /* ok */
      }
      this._audio = null;
    }
    drone.duck(false);
  }

  /**
   * @param {string} who
   * @param {string} text
   * @param {{ audio?: string }} [opts]
   */
  speak(who, text, opts = {}) {
    if (!this.on) return;
    this.stop();
    const token = this._token;
    const file = opts.audio;

    if (file) {
      const url = `${this.base}${file}?v=${encodeURIComponent(this.cacheTag)}`;
      const a = new Audio();
      a.preload = "auto";
      a.volume = 1;
      a.crossOrigin = "anonymous";
      this._audio = a;

      const playClip = () => {
        if (token !== this._token) return;
        a.play().catch((err) => {
          console.warn("[katha] Grok clip play failed", url, err);
          if (err && err.name === "NotAllowedError") window.dispatchEvent(new Event("pix-audio-blocked"));
          // Do NOT fall back to browser TTS on autoplay policy if user already clicked Play
          // Only fall back when the resource is missing
        });
        drone.duck(true);
      };

      a.onended = () => {
        if (token === this._token) {
          this._audio = null;
          drone.duck(false);
        }
      };
      a.onerror = () => {
        console.warn("[katha] Grok clip missing or blocked", url);
        if (token === this._token && text) this._speakBrowser(who, text, token);
      };
      a.oncanplaythrough = playClip;
      a.src = url;
      a.load();
      // Some browsers fire playable before canplaythrough
      if (a.readyState >= 3) playClip();
      return;
    }

    if (text) this._speakBrowser(who, text, token);
  }

  _speakBrowser(who, text, token) {
    if (!text?.trim() || typeof speechSynthesis === "undefined") return;
    if (!this._fallbackVoice) this._pickFallback();
    try {
      speechSynthesis.cancel();
    } catch {
      /* ok */
    }
    const u = new SpeechSynthesisUtterance(text.trim());
    u.pitch = who?.toLowerCase() === "drona" ? 0.75 : 0.85;
    u.rate = 0.88;
    u.volume = 1;
    u.lang = "en-IN";
    if (this._fallbackVoice) u.voice = this._fallbackVoice;
    u.onend = () => {
      if (token === this._token) drone.duck(false);
    };
    if (token !== this._token) return;
    drone.duck(true);
    speechSynthesis.speak(u);
  }

  setEnabled(on) {
    this.on = on;
    if (!on) this.stop();
  }
}

const katha = new Kathavachak();

// ── Palette (phad / pattachitra) ───────────────────────────────
const C = {
  cloth: "#c4a06a",
  clothDark: "#9a7848",
  clothLight: "#dcc08a",
  border: "#1a0c08",
  borderGold: "#c9a227",
  vermillion: "#b83218",
  saffron: "#e08a1e",
  gold: "#e8c547",
  indigo: "#1a2744",
  indigoDeep: "#0e1528",
  leaf: "#2a5a38",
  leafDark: "#1a3a24",
  skin: "#d4a574",
  skinDeep: "#b88858",
  white: "#f4ead4",
  ink: "#1a1008",
  ash: "#5a4838",
  sky: "#3d5a7a",
  skyDusk: "#6a3a4a",
};

// ── Raga underscore (Web Audio) ────────────────────────────────
/**
 * Episode raga beds: tanpura floor + raga phrases + optional tabla.
 * Kathavachak theater — not trailer brass, not licensed film music.
 * Ep 01 Bhupali (morning, no Ma/Ni), Ep 09 Bhairav, Ep 10 Darbari, Ep 11 Megh+Jhaptal, Ep 12 Marwa, Ep 13 Malkauns, Ep 14 Miyan ki Todi,
 * Ep 15 Shree (Purvi thaat, grave sunset);
 * Ep 02 Yaman (evening Kalyan). Unrewritten 03–08 keep a default flute+tabla preset. Do not use that preset on rewritten or new episodes.
 */
const RAGA_RATIOS = {
  S: 1,
  r: 16 / 15,
  R: 9 / 8,
  g: 6 / 5,
  G: 5 / 4,
  m: 4 / 3,
  M: 45 / 32,
  P: 3 / 2,
  d: 8 / 5,
  D: 5 / 3,
  n: 9 / 5,
  N: 15 / 8,
};

const RAGA_PRESETS = {
  puriyadhanashri: {
    // Evening (sandhya) raga of longing, Purvi thaat: komal Re, tivra Ma, komal Dha.
    // Markandeya Ep01 — a lost king and a cast-out merchant. Sparse bansuri, no tabla.
    Sa: 123.47, // B2 tanpura under Orion
    fluteSa: 246.94,
    degrees: ["S", "r", "G", "M", "P", "d", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.44,
    duckLevel: 0.15,
    tanpuraMs: 1250,
  },
  durga: {
    // Audav (pentatonic) Bilawal-thaat raga S R m P D — serene, luminous, heroic devotion (Ep 03 The Light of the Gods).
    Sa: 130.81, // C3
    fluteSa: 261.63,
    degrees: ["S", "R", "m", "P", "D"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.46,
    duckLevel: 0.15,
    tanpuraMs: 1200,
  },
  bhairavi: {
    // Morning/concluding devotional raga S r g m P d n — tender benediction (Ep 13 The Promise).
    Sa: 130.81, // C3
    fluteSa: 261.63,
    degrees: ["S", "r", "g", "m", "P", "d", "n"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.44,
    duckLevel: 0.15,
    tanpuraMs: 1250,
  },
  bhairav: {
    Sa: 130.81, // C3 tanpura under male VO
    fluteSa: 261.63, // C4 bansuri
    degrees: ["S", "r", "G", "m", "P", "d", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.48,
    duckLevel: 0.16,
    tanpuraMs: 1100,
  },
  darbari: {
    Sa: 110, // A2 mandra
    fluteSa: 220,
    degrees: ["S", "R", "g", "m", "P", "d", "n"],
    tabla: "heartbeat",
    voice: "bansuri",
    andolan: "g",
    bedLevel: 0.42,
    duckLevel: 0.14,
    tanpuraMs: 1300,
  },
  megh: {
    Sa: 146.83, // D3
    fluteSa: 293.66,
    degrees: ["S", "R", "m", "P", "n"],
    tabla: "jhaptal",
    voice: "reed",
    beat: 0.34,
    bedLevel: 0.5,
    duckLevel: 0.18,
    tanpuraMs: 1000,
  },
  marwa: {
    // Sunset raga — no Pa. Sparse bansuri, no tabla.
    Sa: 123.47, // B2
    fluteSa: 246.94, // B3
    degrees: ["S", "r", "G", "M", "D", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.46,
    duckLevel: 0.15,
    tanpuraMs: 1200,
  },
  malkauns: {
    // Midnight raga — no Re, no Pa. Deep bansuri, no tabla.
    Sa: 110, // A2
    fluteSa: 220,
    degrees: ["S", "g", "m", "d", "n"],
    tabla: "none",
    voice: "bansuri",
    andolan: "g",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1400,
  },
  todi: {
    // Miyan ki Todi — morning pathos: komal Re/Ga/Dha, tivra Ma, Pa sparing. Sparse bansuri, no tabla.
    Sa: 116.54, // A#2 — between Malkauns A2 and Marwa B2
    fluteSa: 233.08,
    degrees: ["S", "r", "g", "M", "P", "d", "N"],
    tabla: "none",
    voice: "bansuri",
    andolan: "g",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1300,
  },
  bhupali: {
    // Morning pentatonic — no Ma, no Ni. Sparse bansuri, no tabla.
    Sa: 146.83, // D3
    fluteSa: 293.66,
    degrees: ["S", "R", "G", "P", "D"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.46,
    duckLevel: 0.15,
    tanpuraMs: 1200,
  },
  yaman: {
    // Evening Kalyan — tivra Ma. Sparse bansuri, no tabla.
    Sa: 130.81, // C3
    fluteSa: 261.63,
    degrees: ["S", "R", "G", "M", "P", "D", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.46,
    duckLevel: 0.15,
    tanpuraMs: 1200,
  },
  shree: {
    // Shree (Purvi thaat) — grave sunset: komal Re (andolan), tivra Ma, komal Dha; Ga/Dha light. Sparse bansuri, no tabla.
    Sa: 110, // A2 mandra — grave, under male VO
    fluteSa: 220,
    degrees: ["S", "r", "G", "M", "P", "d", "N"],
    tabla: "none",
    voice: "bansuri",
    andolan: "r",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1400,
  },
  adana: {
    // Adana (Asavari/Kafi family, Kanada anga) — heroic late-night cousin of Darbari: komal Ga/Dha/Ni, uttaranga-heavy,
    // bold and brisk with NO slow andolan (that is Darbari's). Sparse bansuri, no tabla.
    Sa: 138.59, // C#3 — a step above Bhairav/Yaman C3, brighter than Darbari's A2 mandra
    fluteSa: 277.18,
    degrees: ["S", "R", "g", "m", "P", "d", "n"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.46,
    duckLevel: 0.15,
    tanpuraMs: 1100,
  },
  multani: {
    // Multani (Todi thaat) — grave late-afternoon (third prahar): komal Re/Ga/Dha, tivra Ma; Re and Dha skipped in the
    // ascent (N S g M P N S'), touched only coming down (S' N d P M g r S); dwell on komal Ga and Pa. Sparse bansuri, no tabla.
    Sa: 103.83, // G#2 mandra — grave, under male VO; distinct from Shree's A2 and Adana's C#3
    fluteSa: 207.65,
    degrees: ["S", "r", "g", "M", "P", "d", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1400,
  },
  sarang: {
    // Brindavani Sarang (Kafi thaat) — bright, fierce midday raga: S R m P N S' up, S' n P m R S down; both Ni,
    // no Ga, no Dha; dwell on Re and Pa. Bansuri over tanpura, no tabla.
    Sa: 110.0, // A2 — under male VO; distinct from Multani's G#2
    fluteSa: 220.0,
    degrees: ["S", "R", "m", "P", "n", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.46,
    duckLevel: 0.15,
    tanpuraMs: 1200,
  },
  bageshri: {
    // Bageshri (Kafi thaat) — late-night raga of longing: n D S g m D n S' up, S' n D m P D g m g R S down;
    // komal Ga and Ni, Pa only lightly touched; dwell on Ma and Dha. Bansuri over tanpura, no tabla.
    Sa: 123.47, // B2 — under male VO; distinct from Sarang's A2
    fluteSa: 246.94,
    degrees: ["S", "R", "g", "m", "P", "D", "n"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1400,
  },
  shankara: {
    // Shankara (Bilawal thaat) — heroic/fierce second-prahar night raga named for Shiva: S G P N D S' up (D grazed),
    // S' N P G P D P G P R G R S down; no Ma, Re weak (descent only); vadi Ga, samvadi Ni, nyasa on Ni. Bansuri, no tabla.
    Sa: 155.56, // D#3 — brighter veer-rasa register under male VO; distinct from Bageshri's B2 and Adana's C#3
    fluteSa: 311.13,
    degrees: ["S", "R", "G", "P", "D", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1200,
  },
  jaunpuri: {
    // Jaunpuri (Asavari thaat) — grave late-morning raga (second prahar of the day): S R m P d n S' up (no Ga in the ascent),
    // S' n d P, m g R S down; komal Ga/Dha/Ni; vadi komal Dha, samvadi komal Ga; pakad m P d, m P, n d P, m g R S. Bansuri, no tabla.
    Sa: 98.0, // G2 mandra — grave karuna under male VO; distinct from Multani's G#2 and Shankara's D#3
    fluteSa: 196.0,
    degrees: ["S", "R", "g", "m", "P", "d", "n"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.44,
    duckLevel: 0.14,
    tanpuraMs: 1300,
  },
  jogiya: {
    // Jogiya (Bhairav thaat) — dawn raga of the jogi, karuna + viraha / vairagya: S r m P d S' up (Ga and Ni omitted in the ascent),
    // S' N d P, d m, P d m, G r S down; komal Re/Dha, shuddha Ga/Ni (light); vadi Ma, samvadi Sa; pakad r m P d, d m, m G r S. Bansuri, no tabla.
    Sa: 116.54, // A#2 — grave karuna under male VO; distinct from Jaunpuri's G2 and Bageshri's B2
    fluteSa: 233.08,
    degrees: ["S", "r", "G", "m", "P", "d", "N"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.42,
    duckLevel: 0.14,
    tanpuraMs: 1300,
  },
  ahirbhairav: {
    // Ahir Bhairav (Bhairav family; Bhairav below, Kafi above) — early-morning raga of shanti: bhakti, gentle sorrow, quiet resolve:
    // S r G m P D n S' up, S' n D P m G r S down; komal Re/Ni, shuddha Ga/Dha; vadi Ma, samvadi Sa; pakad G m r S, D n r S. Bansuri, no tabla.
    Sa: 146.83, // D3 — brighter morning register under male VO; distinct from Jogiya's A#2 and Jaunpuri's G2
    fluteSa: 293.66,
    degrees: ["S", "r", "G", "m", "P", "D", "n"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.42,
    duckLevel: 0.14,
    tanpuraMs: 1300,
  },
  bhimpalasi: {
    // Bhimpalasi (Kafi thaat) — serene afternoon raga (third prahar of the day) of tender longing and quiet wisdom:
    // n S g m P n S' up (Re and Dha skipped in the ascent), S' n D P m g R S down; komal Ga/Ni; vadi Ma, samvadi Sa;
    // pakad n S m, m P g m, g R S. Bansuri over tanpura, no tabla.
    Sa: 130.81, // C3 — warm afternoon register under male VO; distinct from Ahir Bhairav's D3 and Jogiya's A#2
    fluteSa: 261.63,
    degrees: ["S", "R", "g", "m", "P", "D", "n"],
    tabla: "none",
    voice: "bansuri",
    bedLevel: 0.42,
    duckLevel: 0.14,
    tanpuraMs: 1300,
  },
  default: {
    // eps 01–08 — keep close to old FluteTablaBed so they don't jump
    Sa: 293.66,
    fluteSa: 293.66,
    degrees: ["S", "R", "G", "m", "P", "D", "N"],
    tabla: "tintal-lite",
    voice: "bansuri",
    beat: 0.42,
    bedLevel: 0.55,
    duckLevel: 0.22,
    tanpuraMs: 0, // old pad, not full tanpura cycle
  },
};

class RagaBed {
  constructor() {
    this.ctx = null;
    this.master = null;
    this.wet = null;
    this.nodes = [];
    this.timers = [];
    this.on = false;
    this.preset = this._resolvePreset();
    this.Sa = this.preset.Sa;
    this.fluteSa = this.preset.fluteSa;
    this.ratios = RAGA_RATIOS;
    this.scale = null;
    this.beat = this.preset.beat || 0.42;
  }

  _resolvePreset() {
    const named = String(EPISODE.music?.raga || "").toLowerCase().trim();
    const id = String(EPISODE.id || "").replace(/\D/g, "").padStart(2, "0");
    let key = named;
    if (!key) {
      if (id === "01") key = "puriyadhanashri";
      else if (id === "02") key = "yaman";
      else if (id === "09") key = "bhairav";
      else if (id === "10") key = "darbari";
      else if (id === "11") key = "megh";
      else if (id === "12") key = "marwa";
      else if (id === "13") key = "malkauns";
      else if (id === "14") key = "todi";
      else if (id === "15") key = "shree";
      else if (id === "16") key = "adana";
      else if (id === "17") key = "multani";
      else if (id === "18") key = "sarang";
      else if (id === "19") key = "bageshri";
      else if (id === "20") key = "shankara";
      else if (id === "21") key = "jaunpuri";
      else if (id === "22") key = "jogiya";
      else if (id === "23") key = "ahirbhairav";
      else if (id === "24") key = "bhimpalasi";
      else key = "default";
    }
    if (!RAGA_PRESETS[key]) key = "default";
    return { key, ...RAGA_PRESETS[key] };
  }

  async ensure() {
    if (this.ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    this.ctx = new AC();
    this.master = this.ctx.createGain();
    this.master.gain.value = 0;

    // Soft room for flute / reed
    const delay = this.ctx.createDelay(1.0);
    delay.delayTime.value = 0.22;
    const fb = this.ctx.createGain();
    fb.gain.value = 0.18;
    const delayGain = this.ctx.createGain();
    delayGain.gain.value = 0.16;
    delay.connect(fb);
    fb.connect(delay);
    delay.connect(delayGain);
    delayGain.connect(this.master);

    this.wet = this.ctx.createGain();
    this.wet.gain.value = 1;
    this.wet.connect(this.master);
    this.wet.connect(delay);
    this.master.connect(this.ctx.destination);

    const Sa = this.fluteSa;
    const r = this.ratios;
    // Soft path used by the default lyrical phrases (same indices as old bed)
    this.scale = [
      Sa * 0.75,
      Sa,
      Sa * r.R,
      Sa * r.G,
      Sa * r.m,
      Sa * r.P,
      Sa * r.D,
      Sa * r.N,
      Sa * 2,
      Sa * 2 * r.R,
      Sa * 2 * r.G,
    ];
  }

  _track(node) {
    this.nodes.push(node);
    return node;
  }

  /**
   * Ramp master under the kathavachak. No-op if music is off.
   * @param {boolean} speaking
   */
  duck(speaking) {
    if (!this.ctx || !this.on) return;
    const t = this.ctx.currentTime;
    const target = speaking ? this.preset.duckLevel : this.preset.bedLevel;
    const dur = speaking ? 0.12 : 0.25;
    this.master.gain.cancelScheduledValues(t);
    this.master.gain.setValueAtTime(this.master.gain.value, t);
    this.master.gain.linearRampToValueAtTime(target, t + dur);
  }

  /** Quiet Sa–Pa air under the flute (default preset only) */
  _startPad(t0) {
    const Sa = this.Sa;
    for (const [freq, amp] of [
      [Sa * 0.5, 0.012],
      [Sa, 0.01],
      [Sa * 1.5, 0.008],
    ]) {
      const o = this._track(this.ctx.createOscillator());
      const g = this._track(this.ctx.createGain());
      o.type = "sine";
      o.frequency.value = freq;
      g.gain.value = amp;
      o.connect(g);
      g.connect(this.wet);
      o.start(t0);
    }
  }

  /** One tanpura pluck: decaying sine+triangle + short jawari noise */
  _pluckTanpura(freq, when, amp) {
    if (!this.ctx || !this.on) return;
    const t = when;
    const dur = 2.6;
    const out = this._track(this.ctx.createGain());
    out.gain.setValueAtTime(0, t);
    out.gain.linearRampToValueAtTime(amp, t + 0.006);
    out.gain.exponentialRampToValueAtTime(0.001, t + dur);
    out.connect(this.wet);

    const partials = [
      ["sine", 0.72, 1],
      ["triangle", 0.26, 1],
      ["sine", 0.1, 2],
    ];
    for (const [type, level, ratio] of partials) {
      const o = this._track(this.ctx.createOscillator());
      const g = this._track(this.ctx.createGain());
      o.type = type;
      o.frequency.value = freq * ratio;
      g.gain.value = level;
      o.connect(g);
      g.connect(out);
      o.start(t);
      o.stop(t + dur + 0.05);
    }

    const nlen = Math.max(1, Math.floor(this.ctx.sampleRate * 0.04));
    const noiseBuf = this.ctx.createBuffer(1, nlen, this.ctx.sampleRate);
    const data = noiseBuf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / data.length);
    const noise = this._track(this.ctx.createBufferSource());
    noise.buffer = noiseBuf;
    const bp = this._track(this.ctx.createBiquadFilter());
    bp.type = "bandpass";
    bp.frequency.value = Math.min(freq * 6, 2400);
    bp.Q.value = 1.4;
    const ng = this._track(this.ctx.createGain());
    ng.gain.setValueAtTime(amp * 0.2, t);
    ng.gain.exponentialRampToValueAtTime(0.001, t + 0.035);
    noise.connect(bp);
    bp.connect(ng);
    ng.connect(this.wet);
    noise.start(t);
    noise.stop(t + 0.05);
  }

  /** Classic Pa–S–S–s cycle. Quiet sacred floor. */
  _scheduleTanpura() {
    if (!this.on || !this.ctx) return;
    const t0 = this.ctx.currentTime + 0.02;
    const Sa = this.Sa;
    const step = (this.preset.tanpuraMs || 1100) / 1000;
    // Pa (3/2 * Sa/2), Sa, Sa, sa (2*Sa)
    const notes = [
      [0, Sa * (3 / 2) * 0.5, 0.02],
      [1, Sa, 0.026],
      [2, Sa, 0.022],
      [3, Sa * 2, 0.016],
    ];
    for (const [i, freq, amp] of notes) {
      this._pluckTanpura(freq, t0 + i * step, amp);
    }
    const waitMs = 4 * step * 1000 - 20;
    this.timers.push(setTimeout(() => this._scheduleTanpura(), waitMs));
  }

  /**
   * Bansuri-like tone: soft attack, breath noise, gentle vibrato, legato.
   * andolan: slow wide vibrato (Darbari komal ga).
   */
  flute(freq, when, { dur = 1.4, amp = 0.12, glide = 0, andolan = false } = {}) {
    if (!this.ctx || !this.on) return;
    const t = when;
    const out = this._track(this.ctx.createGain());
    // Soft breath-in attack
    out.gain.setValueAtTime(0, t);
    out.gain.linearRampToValueAtTime(amp, t + 0.06);
    out.gain.setValueAtTime(amp * 0.92, t + dur * 0.55);
    out.gain.exponentialRampToValueAtTime(0.001, t + dur);
    out.connect(this.wet);

    // Body: fundamental + soft octave (flute formants)
    const partials = [
      [1, 0.7, "sine"],
      [2, 0.22, "sine"],
      [3, 0.08, "triangle"],
    ];
    for (const [ratio, level, type] of partials) {
      const o = this._track(this.ctx.createOscillator());
      const g = this._track(this.ctx.createGain());
      o.type = type;
      const f0 = freq * ratio;
      o.frequency.setValueAtTime(glide ? f0 * (1 - glide) : f0, t);
      if (glide) o.frequency.linearRampToValueAtTime(f0, t + Math.min(0.12, dur * 0.2));
      // Vibrato (or slow andolan)
      const lfo = this._track(this.ctx.createOscillator());
      const lg = this._track(this.ctx.createGain());
      if (andolan) {
        lfo.frequency.value = 1.35;
        lg.gain.setValueAtTime(0, t);
        lg.gain.linearRampToValueAtTime(f0 * 0.022, t + Math.min(0.35, dur * 0.3));
      } else {
        lfo.frequency.value = 4.8;
        lg.gain.value = f0 * 0.004;
      }
      lfo.connect(lg);
      lg.connect(o.frequency);
      lfo.start(t);
      lfo.stop(t + dur + 0.05);
      g.gain.value = level;
      o.connect(g);
      g.connect(out);
      o.start(t);
      o.stop(t + dur + 0.05);
    }

    // Breath air (bandpassed noise)
    const nlen = Math.max(1, Math.floor(this.ctx.sampleRate * Math.min(dur, 2.5)));
    const noiseBuf = this.ctx.createBuffer(1, nlen, this.ctx.sampleRate);
    const data = noiseBuf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const noise = this._track(this.ctx.createBufferSource());
    noise.buffer = noiseBuf;
    const bp = this._track(this.ctx.createBiquadFilter());
    bp.type = "bandpass";
    bp.frequency.value = Math.min(freq * 2.2, 2800);
    bp.Q.value = 0.8;
    const ng = this._track(this.ctx.createGain());
    ng.gain.setValueAtTime(0, t);
    ng.gain.linearRampToValueAtTime(amp * 0.09, t + 0.08);
    ng.gain.exponentialRampToValueAtTime(0.001, t + dur);
    noise.connect(bp);
    bp.connect(ng);
    ng.connect(this.wet);
    noise.start(t);
    noise.stop(t + dur);
  }

  /**
   * Shehnai-ish reed: odd partials, more noise, less pretty vibrato (Ep 11 Megh).
   */
  reed(freq, when, { dur = 1.4, amp = 0.1, glide = 0 } = {}) {
    if (!this.ctx || !this.on) return;
    const t = when;
    const out = this._track(this.ctx.createGain());
    out.gain.setValueAtTime(0, t);
    out.gain.linearRampToValueAtTime(amp, t + 0.04);
    out.gain.setValueAtTime(amp * 0.9, t + dur * 0.5);
    out.gain.exponentialRampToValueAtTime(0.001, t + dur);
    out.connect(this.wet);

    const partials = [
      [1, 0.55, "triangle"],
      [3, 0.28, "sine"],
      [5, 0.14, "triangle"],
      [2, 0.08, "sine"],
    ];
    for (const [ratio, level, type] of partials) {
      const o = this._track(this.ctx.createOscillator());
      const g = this._track(this.ctx.createGain());
      o.type = type;
      const f0 = freq * ratio;
      o.frequency.setValueAtTime(glide ? f0 * (1 - glide) : f0, t);
      if (glide) o.frequency.linearRampToValueAtTime(f0, t + Math.min(0.1, dur * 0.18));
      const lfo = this._track(this.ctx.createOscillator());
      const lg = this._track(this.ctx.createGain());
      lfo.frequency.value = 3.1;
      lg.gain.value = f0 * 0.0026;
      lfo.connect(lg);
      lg.connect(o.frequency);
      lfo.start(t);
      lfo.stop(t + dur + 0.05);
      g.gain.value = level;
      o.connect(g);
      g.connect(out);
      o.start(t);
      o.stop(t + dur + 0.05);
    }

    const nlen = Math.max(1, Math.floor(this.ctx.sampleRate * Math.min(dur, 2.5)));
    const noiseBuf = this.ctx.createBuffer(1, nlen, this.ctx.sampleRate);
    const data = noiseBuf.getChannelData(0);
    for (let i = 0; i < data.length; i++) data[i] = Math.random() * 2 - 1;
    const noise = this._track(this.ctx.createBufferSource());
    noise.buffer = noiseBuf;
    const bp = this._track(this.ctx.createBiquadFilter());
    bp.type = "bandpass";
    bp.frequency.value = Math.min(freq * 2.6, 3200);
    bp.Q.value = 0.7;
    const ng = this._track(this.ctx.createGain());
    ng.gain.setValueAtTime(0, t);
    ng.gain.linearRampToValueAtTime(amp * 0.16, t + 0.05);
    ng.gain.exponentialRampToValueAtTime(0.001, t + dur);
    noise.connect(bp);
    bp.connect(ng);
    ng.connect(this.wet);
    noise.start(t);
    noise.stop(t + dur);
  }

  /** Tabla-ish: bayan (dha) low boom + dayan (tin/na) click */
  tabla(kind, when, amp = 0.2) {
    if (!this.ctx || !this.on) return;
    const t = when;
    if (kind === "dha" || kind === "dhin") {
      // Low bayan: pitch drop sine
      const o = this._track(this.ctx.createOscillator());
      const g = this._track(this.ctx.createGain());
      o.type = "sine";
      const f0 = kind === "dhin" ? 95 : 72;
      o.frequency.setValueAtTime(f0, t);
      o.frequency.exponentialRampToValueAtTime(38, t + 0.14);
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(amp * 0.55, t + 0.004);
      g.gain.exponentialRampToValueAtTime(0.001, t + 0.28);
      o.connect(g);
      g.connect(this.master);
      o.start(t);
      o.stop(t + 0.32);
    } else {
      // tin / na / ke: high slap
      const nlen = Math.floor(this.ctx.sampleRate * 0.05);
      const noiseBuf = this.ctx.createBuffer(1, nlen, this.ctx.sampleRate);
      const data = noiseBuf.getChannelData(0);
      for (let i = 0; i < data.length; i++) data[i] = (Math.random() * 2 - 1) * (1 - i / data.length);
      const noise = this._track(this.ctx.createBufferSource());
      noise.buffer = noiseBuf;
      const bp = this._track(this.ctx.createBiquadFilter());
      bp.type = kind === "na" ? "highpass" : "bandpass";
      bp.frequency.value = kind === "na" ? 1800 : 900;
      bp.Q.value = kind === "ke" ? 1.2 : 3.5;
      const g = this._track(this.ctx.createGain());
      const peak = amp * (kind === "tin" ? 0.28 : 0.18);
      g.gain.setValueAtTime(0, t);
      g.gain.linearRampToValueAtTime(peak, t + 0.002);
      g.gain.exponentialRampToValueAtTime(0.001, t + (kind === "tin" ? 0.08 : 0.05));
      noise.connect(bp);
      bp.connect(g);
      g.connect(this.master);
      noise.start(t);
      noise.stop(t + 0.06);

      // Brief tonal ping
      if (kind === "tin" || kind === "na") {
        const o = this._track(this.ctx.createOscillator());
        const og = this._track(this.ctx.createGain());
        o.type = "triangle";
        o.frequency.setValueAtTime(kind === "tin" ? 420 : 520, t);
        o.frequency.exponentialRampToValueAtTime(280, t + 0.06);
        og.gain.setValueAtTime(amp * 0.12, t);
        og.gain.exponentialRampToValueAtTime(0.001, t + 0.07);
        o.connect(og);
        og.connect(this.master);
        o.start(t);
        o.stop(t + 0.08);
      }
    }
  }

  _scheduleTablaLoop() {
    if (!this.on || !this.ctx) return;
    const t0 = this.ctx.currentTime + 0.04;
    const b = this.beat;
    // Light tintal-ish 8-beat feel: Dha - tin tin Na | Dha - dhin Na
    const pattern = [
      [0, "dha", 0.22],
      [1, "ke", 0.08],
      [2, "tin", 0.16],
      [3, "tin", 0.14],
      [4, "na", 0.15],
      [5, "ke", 0.07],
      [6, "dhin", 0.18],
      [7, "na", 0.14],
    ];
    for (const [beat, kind, amp] of pattern) {
      // occasional skip for air
      if (Math.random() > 0.92 && kind === "ke") continue;
      this.tabla(kind, t0 + beat * b, amp * (0.85 + Math.random() * 0.2));
    }
    const waitMs = 8 * b * 1000 - 20;
    this.timers.push(setTimeout(() => this._scheduleTablaLoop(), waitMs));
  }

  /** Jhaptal 10 matras 2+3+2+3: Dhin Na | Dhin Dhin Na | Tin Na | Dhin Dhin Na */
  _scheduleJhaptal() {
    if (!this.on || !this.ctx) return;
    const t0 = this.ctx.currentTime + 0.04;
    const b = this.beat;
    const pattern = [
      [0, "dhin", 0.16],
      [1, "na", 0.12],
      [2, "dhin", 0.15],
      [3, "dhin", 0.17],
      [4, "na", 0.13],
      [5, "tin", 0.14],
      [6, "na", 0.11],
      [7, "dhin", 0.16],
      [8, "dhin", 0.18],
      [9, "na", 0.13],
    ];
    for (const [beat, kind, amp] of pattern) {
      this.tabla(kind, t0 + beat * b, amp * (0.85 + Math.random() * 0.2));
    }
    const waitMs = 10 * b * 1000 - 20;
    this.timers.push(setTimeout(() => this._scheduleJhaptal(), waitMs));
  }

  /** Very sparse bayan — Darbari heartbeat */
  _scheduleHeartbeat() {
    if (!this.on || !this.ctx) return;
    this.tabla("dha", this.ctx.currentTime + 0.02, 0.1);
    const waitMs = (7.5 + Math.random() * 1.5) * 1000;
    this.timers.push(setTimeout(() => this._scheduleHeartbeat(), waitMs));
  }

  _noteFreq(deg, oct = 0) {
    const ratio = this.ratios[deg] ?? 1;
    return this.fluteSa * ratio * (2 ** oct);
  }

  _playDegree(deg, oct, when, dur) {
    const freq = this._noteFreq(deg, oct);
    const andolan = this.preset.andolan === deg;
    const amp = 0.06 + Math.random() * 0.04;
    const glide = Math.random() > 0.55 ? 0.03 : 0;
    const spec = { dur: dur * (0.9 + Math.random() * 0.2), amp, glide, andolan };
    if (this.preset.voice === "reed") this.reed(freq, when, spec);
    else this.flute(freq, when, spec);
  }

  _ragaPhrases() {
    const key = this.preset.key;
    if (key === "bhairav") {
      // pakad-ish, slow
      return [
        [
          [0, "S", 0, 1.4],
          [1.5, "r", 0, 1.4],
          [3.0, "G", 0, 1.5],
          [4.6, "m", 0, 1.8],
        ],
        [
          [0, "G", 0, 1.3],
          [1.4, "m", 0, 1.2],
          [2.7, "r", 0, 1.4],
          [4.2, "S", 0, 1.8],
        ],
        [
          [0, "P", 0, 1.4],
          [1.5, "d", 0, 1.3],
          [2.9, "N", 0, 1.4],
          [4.4, "S", 1, 2.0],
        ],
        [
          [0, "G", 0, 1.3],
          [1.4, "m", 0, 1.3],
          [2.8, "d", 0, 1.5],
          [4.4, "P", 0, 1.8],
        ],
        [
          [0, "N", 0, 1.1],
          [1.2, "d", 0, 1.0],
          [2.3, "P", 0, 1.1],
          [3.5, "m", 0, 1.0],
          [4.6, "G", 0, 1.1],
          [5.8, "r", 0, 1.2],
          [7.1, "S", 0, 1.8],
        ],
      ];
    }
    if (key === "darbari") {
      // very slow, space between notes; andolan on g
      return [
        [
          [0, "n", 0, 1.6],
          [2.2, "S", 0, 1.8],
          [4.5, "R", 0, 1.6],
          [6.6, "g", 0, 2.4],
        ],
        [
          [0, "g", 0, 2.6],
          [3.2, "m", 0, 1.6],
          [5.2, "R", 0, 1.6],
          [7.2, "S", 0, 2.2],
        ],
        [
          [0, "P", 0, 1.8],
          [2.2, "d", 0, 1.6],
          [4.2, "n", 0, 1.8],
          [6.4, "S", 1, 2.2],
        ],
        [
          [0, "S", 1, 1.8],
          [2.2, "n", 0, 1.6],
          [4.2, "d", 0, 1.8],
          [6.4, "P", 0, 2.2],
        ],
      ];
    }
    if (key === "yaman") {
      // evening Kalyan — S R G M P D N
      return [
        [
          [0, "N", 0, 1.5],
          [1.7, "R", 0, 1.4],
          [3.3, "G", 0, 1.6],
        ],
        [
          [0, "G", 0, 1.4],
          [1.6, "M", 0, 1.5],
          [3.3, "P", 0, 1.6],
          [5.1, "N", 0, 1.6],
        ],
        [
          [0, "P", 0, 1.5],
          [1.7, "D", 0, 1.4],
          [3.3, "N", 0, 1.5],
          [5.0, "S", 1, 1.8],
        ],
        [
          [0, "G", 0, 1.5],
          [1.7, "R", 0, 1.4],
          [3.3, "S", 0, 1.8],
        ],
      ];
    }
    if (key === "bhupali") {
      // morning, no Ma no Ni — S R G P D
      return [
        [
          [0, "S", 0, 1.6],
          [1.8, "R", 0, 1.4],
          [3.4, "G", 0, 1.6],
        ],
        [
          [0, "G", 0, 1.4],
          [1.6, "P", 0, 1.6],
          [3.4, "D", 0, 1.6],
          [5.2, "S", 1, 1.8],
        ],
        [
          [0, "P", 0, 1.5],
          [1.7, "G", 0, 1.4],
          [3.2, "R", 0, 1.5],
          [4.9, "S", 0, 1.8],
        ],
        [
          [0, "D", 0, 1.6],
          [1.8, "P", 0, 1.5],
          [3.5, "G", 0, 1.6],
        ],
      ];
    }
    if (key === "malkauns") {
      // midnight, no Re no Pa — S g m d n
      return [
        [
          [0, "S", 0, 1.8],
          [2.0, "g", 0, 2.2],
          [4.4, "m", 0, 1.8],
        ],
        [
          [0, "m", 0, 1.6],
          [1.8, "d", 0, 1.8],
          [3.8, "n", 0, 1.6],
          [5.6, "S", 1, 2.0],
        ],
        [
          [0, "n", 0, 1.8],
          [2.0, "d", 0, 1.6],
          [3.8, "m", 0, 1.8],
          [5.8, "g", 0, 2.2],
        ],
        [
          [0, "g", 0, 2.4],
          [2.8, "S", 0, 2.0],
        ],
      ];
    }
    if (key === "todi") {
      // Miyan ki Todi — r g r S / d N S / M d N S' ; Pa only touched
      return [
        [
          [0, "d", -1, 1.6],
          [1.8, "N", -1, 1.4],
          [3.4, "S", 0, 1.6],
          [5.2, "r", 0, 1.6],
          [7.0, "g", 0, 2.4],
        ],
        [
          [0, "g", 0, 2.2],
          [2.4, "r", 0, 1.6],
          [4.2, "S", 0, 2.0],
        ],
        [
          [0, "r", 0, 1.4],
          [1.6, "g", 0, 1.6],
          [3.4, "M", 0, 1.6],
          [5.2, "d", 0, 2.0],
        ],
        [
          [0, "M", 0, 1.4],
          [1.6, "d", 0, 1.5],
          [3.3, "N", 0, 1.5],
          [5.0, "S", 1, 2.2],
        ],
        [
          [0, "d", 0, 1.6],
          [1.8, "M", 0, 1.4],
          [3.4, "g", 0, 1.8],
          [5.4, "r", 0, 1.4],
          [7.0, "S", 0, 2.2],
        ],
      ];
    }
    if (key === "marwa") {
      // sunset, no Pa — N r G / D N S
      return [
        [
          [0, "N", 0, 1.6],
          [1.8, "r", 0, 1.5],
          [3.4, "G", 0, 1.8],
        ],
        [
          [0, "G", 0, 1.4],
          [1.6, "M", 0, 1.5],
          [3.3, "D", 0, 1.8],
          [5.3, "N", 0, 1.6],
        ],
        [
          [0, "D", 0, 1.6],
          [1.8, "N", 0, 1.4],
          [3.4, "S", 1, 2.0],
        ],
        [
          [0, "r", 0, 1.5],
          [1.7, "S", 0, 1.8],
          [3.8, "N", -1, 1.8],
        ],
      ];
    }
    if (key === "shree") {
      // Shree — S r r P / M G r / G r S ; aroha S r M P N S' ; avaroha S' N d P M G r S. Ga/Dha only touched.
      return [
        [
          [0, "S", 0, 1.6],
          [1.8, "r", 0, 2.4],
          [4.4, "P", 0, 2.2],
        ],
        [
          [0, "P", 0, 1.6],
          [1.8, "M", 0, 1.5],
          [3.5, "G", 0, 0.9],
          [4.5, "r", 0, 2.4],
        ],
        [
          [0, "G", 0, 0.9],
          [1.0, "r", 0, 2.2],
          [3.4, "S", 0, 2.2],
        ],
        [
          [0, "r", 0, 1.6],
          [1.8, "M", 0, 1.5],
          [3.5, "P", 0, 1.6],
          [5.3, "N", 0, 1.5],
          [7.0, "S", 1, 2.4],
        ],
        [
          [0, "S", 1, 1.6],
          [1.8, "N", 0, 1.4],
          [3.4, "d", 0, 0.9],
          [4.4, "P", 0, 2.0],
        ],
      ];
    }
    if (key === "jogiya") {
      // Jogiya — S r m P / m P d, d m / P d S' N d P / d m P d m / m G r S. Ga and Ni never in the ascent; dwell on Ma and komal Dha.
      return [
        [
          [0, "S", 0, 1.2],
          [1.4, "r", 0, 1.0],
          [2.6, "m", 0, 1.4],
          [4.2, "P", 0, 2.0],
        ],
        [
          [0, "m", 0, 1.0],
          [1.2, "P", 0, 1.0],
          [2.4, "d", 0, 2.2],
          [4.8, "m", 0, 2.2],
        ],
        [
          [0, "P", 0, 1.0],
          [1.2, "d", 0, 1.2],
          [2.6, "S", 1, 1.8],
          [4.6, "N", 0, 0.8],
          [5.6, "d", 0, 1.2],
          [7.0, "P", 0, 2.0],
        ],
        [
          [0, "d", 0, 1.2],
          [1.4, "m", 0, 1.0],
          [2.6, "P", 0, 1.0],
          [3.8, "d", 0, 1.2],
          [5.2, "m", 0, 2.0],
        ],
        [
          [0, "m", 0, 1.4],
          [1.6, "G", 0, 1.0],
          [2.8, "r", 0, 1.2],
          [4.2, "S", 0, 2.6],
        ],
      ];
    }
    if (key === "bhimpalasi") {
      // Bhimpalasi — n S g m / m P g m / m P n S' / S' n D P m / m g R S. Dwell on Ma; komal Ga and Ni; Re, Dha only coming down.
      return [
        [
          [0, "n", -1, 1.0],
          [1.2, "S", 0, 1.2],
          [2.6, "g", 0, 1.0],
          [3.8, "m", 0, 2.4],
        ],
        [
          [0, "m", 0, 1.0],
          [1.2, "P", 0, 1.2],
          [2.6, "g", 0, 1.0],
          [3.8, "m", 0, 2.2],
        ],
        [
          [0, "m", 0, 1.0],
          [1.2, "P", 0, 1.0],
          [2.4, "n", 0, 1.2],
          [3.8, "S", 1, 2.2],
        ],
        [
          [0, "S", 1, 1.2],
          [1.4, "n", 0, 1.0],
          [2.6, "D", 0, 1.0],
          [3.8, "P", 0, 1.2],
          [5.2, "m", 0, 2.2],
        ],
        [
          [0, "m", 0, 1.0],
          [1.2, "g", 0, 1.4],
          [2.8, "R", 0, 1.0],
          [4.0, "S", 0, 2.6],
        ],
      ];
    }
    if (key === "ahirbhairav") {
      // Ahir Bhairav — S r G m / G m r S / m P D n S' / S' n D P m / D n r S. Dwell on Ma; komal Re and komal Ni, shuddha Dha.
      return [
        [
          [0, "S", 0, 1.2],
          [1.4, "r", 0, 1.0],
          [2.6, "G", 0, 1.2],
          [4.0, "m", 0, 2.2],
        ],
        [
          [0, "G", 0, 1.0],
          [1.2, "m", 0, 1.4],
          [2.8, "r", 0, 1.2],
          [4.2, "S", 0, 2.2],
        ],
        [
          [0, "m", 0, 1.0],
          [1.2, "P", 0, 1.0],
          [2.4, "D", 0, 1.2],
          [3.8, "n", 0, 1.0],
          [5.0, "S", 1, 2.2],
        ],
        [
          [0, "S", 1, 1.2],
          [1.4, "n", 0, 1.0],
          [2.6, "D", 0, 1.2],
          [4.0, "P", 0, 1.0],
          [5.2, "m", 0, 2.2],
        ],
        [
          [0, "D", -1, 1.2],
          [1.4, "n", -1, 1.0],
          [2.6, "r", 0, 1.2],
          [4.0, "S", 0, 2.6],
        ],
      ];
    }
    if (key === "jaunpuri") {
      // Jaunpuri — S R m P / m P d, m P / P d n S' n d P / d m P g R m P / m g R S. Ga never in the ascent; dwell on komal Dha.
      return [
        [
          [0, "S", 0, 1.2],
          [1.4, "R", 0, 1.0],
          [2.6, "m", 0, 1.2],
          [4.0, "P", 0, 2.2],
        ],
        [
          [0, "m", 0, 1.0],
          [1.2, "P", 0, 1.0],
          [2.4, "d", 0, 2.0],
          [4.6, "m", 0, 0.8],
          [5.6, "P", 0, 2.0],
        ],
        [
          [0, "P", 0, 1.0],
          [1.2, "d", 0, 1.0],
          [2.4, "n", 0, 1.0],
          [3.6, "S", 1, 1.6],
          [5.4, "n", 0, 0.8],
          [6.4, "d", 0, 1.2],
          [7.8, "P", 0, 2.0],
        ],
        [
          [0, "d", 0, 1.2],
          [1.4, "m", 0, 0.8],
          [2.4, "P", 0, 1.0],
          [3.6, "g", 0, 1.4],
          [5.2, "R", 0, 0.8],
          [6.2, "m", 0, 0.8],
          [7.2, "P", 0, 2.0],
        ],
        [
          [0, "m", 0, 1.2],
          [1.4, "g", 0, 1.4],
          [3.0, "R", 0, 1.0],
          [4.2, "S", 0, 2.6],
        ],
      ];
    }
    if (key === "shankara") {
      // Shankara — S G P / G P N D S' N / S' N P / G P D P G / P R G R S. Ma never sounded; Re only in descent.
      return [
        [
          [0, "S", 0, 1.4],
          [1.6, "G", 0, 1.6],
          [3.4, "P", 0, 2.2],
        ],
        [
          [0, "G", 0, 1.0],
          [1.2, "P", 0, 1.2],
          [2.6, "N", 0, 1.0],
          [3.8, "D", 0, 0.6],
          [4.6, "S", 1, 1.4],
          [6.2, "N", 0, 2.2],
        ],
        [
          [0, "S", 1, 1.6],
          [1.8, "N", 0, 1.4],
          [3.4, "P", 0, 2.2],
        ],
        [
          [0, "G", 0, 1.2],
          [1.4, "P", 0, 1.0],
          [2.6, "D", 0, 0.8],
          [3.6, "P", 0, 1.2],
          [5.0, "G", 0, 2.0],
        ],
        [
          [0, "P", 0, 1.2],
          [1.4, "R", 0, 0.8],
          [2.4, "G", 0, 1.4],
          [4.0, "R", 0, 0.8],
          [5.0, "S", 0, 2.6],
        ],
      ];
    }
    if (key === "bageshri") {
      // Bageshri — n D S g m / m D n S' / S' n D m / m P D g m / g R S. Pa only as a light touch.
      return [
        [
          [0, "n", -1, 1.4],
          [1.6, "D", -1, 1.4],
          [3.2, "S", 0, 1.8],
          [5.2, "g", 0, 1.4],
          [6.8, "m", 0, 2.2],
        ],
        [
          [0, "m", 0, 1.4],
          [1.6, "D", 0, 1.6],
          [3.4, "n", 0, 1.4],
          [5.0, "S", 1, 2.4],
        ],
        [
          [0, "S", 1, 1.6],
          [1.8, "n", 0, 1.4],
          [3.4, "D", 0, 1.8],
          [5.4, "m", 0, 2.0],
        ],
        [
          [0, "m", 0, 1.2],
          [1.4, "P", 0, 0.8],
          [2.4, "D", 0, 1.4],
          [4.0, "g", 0, 1.4],
          [5.6, "m", 0, 1.6],
        ],
        [
          [0, "g", 0, 1.4],
          [1.6, "R", 0, 1.4],
          [3.2, "S", 0, 2.6],
        ],
      ];
    }
    if (key === "sarang") {
      // Brindavani Sarang — N S R m P / m P N S' / S' n P m R / R m R S. Ga and Dha never sounded.
      return [
        [
          [0, "N", -1, 1.4],
          [1.6, "S", 0, 1.4],
          [3.2, "R", 0, 2.0],
          [5.4, "m", 0, 1.4],
          [7.0, "P", 0, 2.2],
        ],
        [
          [0, "m", 0, 1.4],
          [1.6, "P", 0, 1.6],
          [3.4, "N", 0, 1.4],
          [5.0, "S", 1, 2.4],
        ],
        [
          [0, "S", 1, 1.6],
          [1.8, "n", 0, 1.4],
          [3.4, "P", 0, 1.8],
          [5.4, "m", 0, 1.4],
          [7.0, "R", 0, 2.0],
        ],
        [
          [0, "R", 0, 1.4],
          [1.6, "m", 0, 1.4],
          [3.2, "R", 0, 1.4],
          [4.8, "S", 0, 2.4],
        ],
      ];
    }
    if (key === "multani") {
      // Multani — N S g M P / M g M P / P N S' / S' N d P / M g r S. Re and Dha only in descent.
      return [
        [
          [0, "N", -1, 1.6],
          [1.8, "S", 0, 1.6],
          [3.6, "g", 0, 2.2],
          [6.0, "M", 0, 1.4],
          [7.6, "P", 0, 2.2],
        ],
        [
          [0, "M", 0, 1.4],
          [1.6, "g", 0, 2.0],
          [3.8, "M", 0, 1.4],
          [5.4, "P", 0, 2.2],
        ],
        [
          [0, "P", 0, 1.6],
          [1.8, "N", 0, 1.6],
          [3.6, "S", 1, 2.4],
        ],
        [
          [0, "S", 1, 1.8],
          [2.0, "N", 0, 1.4],
          [3.6, "d", 0, 1.2],
          [5.0, "P", 0, 2.2],
        ],
        [
          [0, "M", 0, 1.4],
          [1.6, "g", 0, 2.0],
          [3.8, "r", 0, 1.2],
          [5.2, "S", 0, 2.4],
        ],
      ];
    }
    if (key === "megh") {
      // circling, not lyrical — walking the wheel
      return [
        [
          [0, "S", 0, 0.9],
          [0.85, "R", 0, 0.85],
          [1.65, "m", 0, 0.9],
          [2.5, "P", 0, 1.2],
        ],
        [
          [0, "P", 0, 0.8],
          [0.75, "n", 0, 0.75],
          [1.45, "S", 1, 1.0],
          [2.4, "n", 0, 0.8],
          [3.15, "P", 0, 1.1],
        ],
        [
          [0, "m", 0, 0.9],
          [0.85, "R", 0, 0.9],
          [1.7, "S", 0, 1.3],
        ],
        [
          [0, "S", 0, 0.8],
          [0.75, "m", 0, 0.8],
          [1.5, "P", 0, 0.8],
          [2.25, "n", 0, 0.85],
          [3.05, "S", 1, 1.2],
        ],
      ];
    }
    return [];
  }

  _phraseGap() {
    const key = this.preset.key;
    if (key === "bhairav") return 2.5 + Math.random() * 2.5;
    if (key === "darbari") return 4 + Math.random() * 3;
    if (key === "megh") return 1.6 + Math.random() * 1.4;
    if (key === "marwa") return 3.2 + Math.random() * 2.2;
    if (key === "yaman") return 3.0 + Math.random() * 2.0;
    if (key === "bhupali") return 3.0 + Math.random() * 2.0;
    if (key === "malkauns") return 3.8 + Math.random() * 2.4;
    if (key === "todi") return 3.6 + Math.random() * 2.4;
    if (key === "shree") return 4.0 + Math.random() * 2.6;
    if (key === "multani") return 4.0 + Math.random() * 2.6;
    if (key === "sarang") return 3.6 + Math.random() * 2.4;
    if (key === "bageshri") return 4.2 + Math.random() * 2.6;
    if (key === "shankara") return 3.8 + Math.random() * 2.4;
    if (key === "jaunpuri") return 4.0 + Math.random() * 2.6;
    if (key === "jogiya") return 4.2 + Math.random() * 2.6;
    if (key === "ahirbhairav") return 4.0 + Math.random() * 2.6;
    if (key === "bhimpalasi") return 4.0 + Math.random() * 2.6;
    return 1.2 + Math.random() * 2.0;
  }

  _scheduleRagaPhrase() {
    if (!this.on || !this.ctx) return;
    const t0 = this.ctx.currentTime + 0.08;
    const phrases = this._ragaPhrases();
    if (!phrases.length) return;
    const phrase = phrases[(Math.random() * phrases.length) | 0];
    let lastEnd = 0;
    for (const [at, deg, oct, dur] of phrase) {
      this._playDegree(deg, oct, t0 + at, dur);
      lastEnd = Math.max(lastEnd, at + dur);
    }
    const waitMs = (lastEnd + this._phraseGap()) * 1000;
    this.timers.push(setTimeout(() => this._scheduleRagaPhrase(), waitMs));
  }

  _scheduleFlutePhrase() {
    if (!this.on || !this.ctx) return;
    const t0 = this.ctx.currentTime + 0.08;
    const sc = this.scale;
    // Lyrical, unhurried flute lines (default / Bilawal-ish)
    const phrases = [
      [
        [0, 1, 1.1],
        [1.0, 3, 0.9],
        [1.9, 5, 1.2],
        [3.2, 4, 0.8],
        [4.1, 5, 1.4],
      ],
      [
        [0, 5, 0.7],
        [0.75, 6, 0.7],
        [1.5, 8, 1.3],
        [2.9, 5, 0.9],
        [3.9, 3, 1.1],
      ],
      [
        [0, 2, 0.85],
        [0.9, 4, 0.85],
        [1.8, 5, 0.7],
        [2.5, 7, 1.2],
        [3.8, 5, 1.0],
        [4.9, 4, 1.1],
      ],
      [
        [0, 8, 1.0],
        [1.1, 7, 0.75],
        [1.9, 5, 0.9],
        [2.9, 6, 0.8],
        [3.8, 8, 1.3],
      ],
    ];
    const phrase = phrases[(Math.random() * phrases.length) | 0];
    let lastEnd = 0;
    for (const [at, deg, dur] of phrase) {
      const freq = sc[deg % sc.length];
      const glide = Math.random() > 0.55 ? 0.03 : 0;
      this.flute(freq, t0 + at, {
        dur: dur * (0.9 + Math.random() * 0.2),
        amp: 0.09 + Math.random() * 0.05,
        glide,
      });
      lastEnd = Math.max(lastEnd, at + dur);
    }
    const waitMs = (lastEnd + 1.2 + Math.random() * 2.0) * 1000;
    this.timers.push(setTimeout(() => this._scheduleFlutePhrase(), waitMs));
  }

  _scheduleMelody() {
    if (this.preset.key === "default") this._scheduleFlutePhrase();
    else this._scheduleRagaPhrase();
  }

  async start() {
    await this.ensure();
    if (this.ctx.state === "suspended") await this.ctx.resume();
    if (this.on) return;
    this.on = true;
    const t = this.ctx.currentTime;
    const p = this.preset;
    const key = p.key;

    if (p.tanpuraMs > 0) this._scheduleTanpura();
    else this._startPad(t);

    if (key === "darbari") {
      // Low Sa only, long, quiet
      this.flute(this.fluteSa, t + 0.35, { dur: 2.8, amp: 0.07, glide: 0.02 });
    } else if (key === "default") {
      this.flute(this.Sa, t + 0.2, { dur: 1.5, amp: 0.11, glide: 0.02 });
      this.flute(this.Sa * 1.5, t + 1.5, { dur: 1.3, amp: 0.1, glide: 0.025 });
    } else {
      // Bhairav / Megh: one tonic breath (not a major-key arpeggio)
      const tonic = (freq, when, opts) =>
        p.voice === "reed" ? this.reed(freq, when, opts) : this.flute(freq, when, opts);
      tonic(this.fluteSa, t + 0.35, { dur: 1.8, amp: 0.085, glide: 0.02 });
    }

    if (p.tabla === "heartbeat") {
      this.timers.push(setTimeout(() => this._scheduleHeartbeat(), 1800));
    } else if (p.tabla === "jhaptal") {
      this.timers.push(setTimeout(() => this._scheduleJhaptal(), 480));
    } else if (p.tabla === "tintal-lite") {
      this.timers.push(setTimeout(() => this._scheduleTablaLoop(), 400));
    }

    const melodyDelay = key === "darbari" ? 4200 : key === "malkauns" ? 4000 : key === "todi" ? 3800 : key === "shree" ? 4000 : key === "multani" ? 4000 : key === "sarang" ? 3600 : key === "bageshri" ? 4000 : key === "shankara" ? 3600 : key === "jaunpuri" ? 3800 : key === "jogiya" ? 4000 : key === "ahirbhairav" ? 3800 : key === "bhimpalasi" ? 3800 : key === "bhupali" ? 3400 : key === "yaman" ? 3400 : key === "bhairav" ? 3200 : key === "marwa" ? 3600 : key === "megh" ? 2400 : 2200;
    this.timers.push(setTimeout(() => this._scheduleMelody(), melodyDelay));

    this.master.gain.cancelScheduledValues(t);
    this.master.gain.setValueAtTime(this.master.gain.value, t);
    this.master.gain.linearRampToValueAtTime(p.bedLevel, t + 0.8);
  }

  stop() {
    if (!this.ctx || !this.on) return;
    const t = this.ctx.currentTime;
    this.master.gain.cancelScheduledValues(t);
    this.master.gain.linearRampToValueAtTime(0, t + 0.5);
    this.on = false;
    for (const id of this.timers) clearTimeout(id);
    this.timers = [];
    setTimeout(() => {
      for (const n of this.nodes) {
        try {
          n.stop?.();
          n.disconnect?.();
        } catch {
          /* ok */
        }
      }
      this.nodes = [];
    }, 600);
  }

  async toggle() {
    if (this.on) this.stop();
    else await this.start();
    return this.on;
  }
}
const drone = new RagaBed();


// ── Canvas cinematic plates ────────────────────────────────────
const canvas = document.createElement("canvas");
const ctx = canvas.getContext("2d", { alpha: false });
host.appendChild(canvas);

let W = 0;
let H = 0;
let dpr = 1;

function resize() {
  dpr = Math.min(devicePixelRatio || 1, 2);
  W = innerWidth;
  H = innerHeight;
  canvas.width = Math.floor(W * dpr);
  canvas.height = Math.floor(H * dpr);
  canvas.style.width = `${W}px`;
  canvas.style.height = `${H}px`;
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
}
addEventListener("resize", resize);
resize();

// Load plates
const plateCache = new Map();
const plateBase = EPISODE.stillsDir || `episodes/${EPISODE.slug || "01-king-and-merchant"}/stills/`;
const plateCacheTag = EPISODE.voice?.cache || "v1";

function loadPlate(name) {
  if (plateCache.has(name)) return plateCache.get(name);
  const file = EPISODE.plates?.[name];
  const img = new Image();
  img.decoding = "async";
  const entry = { img, ready: false, name };
  if (file) {
    img.onload = () => {
      entry.ready = true;
    };
    img.onerror = () => {
      entry.ready = false;
    };
    img.src = `${plateBase}${file}?v=${encodeURIComponent(plateCacheTag)}-plates`;
  }
  plateCache.set(name, entry);
  return entry;
}

// Preload all
if (EPISODE.plates) {
  for (const k of Object.keys(EPISODE.plates)) loadPlate(k);
}

// State
let playing = false;
let t = 0;
let lastBeatIdx = -1;
let ended = false;

// Dual buffer for crossfade
let plateA = "wide";
let plateB = "wide";
let fade = 1; // 0 = A fully, 1 = B fully
let fadeTarget = 1;
let zoom = 1.05;
let zoomT = 1.05;
let panX = 0;
let panXT = 0;
let panY = 0;
let panYT = 0;

function applyBeat(idx, { speak = true } = {}) {
  const b = EPISODE.beats[idx];
  if (!b) return;

  const nextPlate = b.plate || "wide";
  loadPlate(nextPlate);
  if (nextPlate !== plateB) {
    plateA = plateB;
    plateB = nextPlate;
    fade = 0;
    fadeTarget = 1;
  }
  zoomT = b.zoom ?? 1.08;
  panXT = b.panX ?? 0;
  panYT = b.panY ?? 0;

  if (b.who || b.text) {
    dialogueEl.classList.remove("hidden");
    whoEl.textContent = b.who || "";
    lineEl.textContent = b.text || "";
  } else {
    dialogueEl.classList.add("hidden");
    katha.stop();
  }

  if (speak && playing && (b.text || b.audio)) {
    katha.speak(b.who || "Narrator", b.text || "", { audio: b.audio });
  }
}

function updateBeat(time, opts) {
  let idx = 0;
  for (let i = 0; i < EPISODE.beats.length; i++) {
    if (time >= EPISODE.beats[i].t) idx = i;
  }
  if (idx !== lastBeatIdx) {
    lastBeatIdx = idx;
    applyBeat(idx, opts);
  }
}

function resetPlay() {
  t = 0;
  playing = false;
  ended = false;
  lastBeatIdx = -1;
  plateA = "wide";
  plateB = "wide";
  fade = 1;
  fadeTarget = 1;
  zoom = 1.05;
  zoomT = 1.05;
  panX = 0;
  panXT = 0;
  panY = 0;
  panYT = 0;
  katha.stop();
  endCard.classList.remove("show");
  btnPlay.textContent = "Play";
  applyBeat(0, { speak: false });
  lastBeatIdx = 0;
}

function fmt(sec) {
  const s = Math.max(0, Math.floor(sec));
  const m = Math.floor(s / 60);
  const r = s % 60;
  return `${m}:${r.toString().padStart(2, "0")}`;
}

/** Cover-fit image with Ken Burns zoom + pan (−0.5..0.5) */
function drawPlateCover(entry, z, px, py, alpha) {
  if (!entry?.ready || !entry.img.naturalWidth) return false;
  const img = entry.img;
  const iw = img.naturalWidth;
  const ih = img.naturalHeight;
  // cover base
  const cover = Math.max(W / iw, H / ih) * z;
  const dw = iw * cover;
  const dh = ih * cover;
  // pan: shift within extra space
  const maxOx = Math.max(0, (dw - W) / 2);
  const maxOy = Math.max(0, (dh - H) / 2);
  const ox = (W - dw) / 2 + px * maxOx * 2;
  const oy = (H - dh) / 2 + py * maxOy * 2;
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.drawImage(img, ox, oy, dw, dh);
  ctx.restore();
  return true;
}

function drawFallback(label) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, "#1a0a28");
  g.addColorStop(0.5, "#2a1810");
  g.addColorStop(1, "#0a0614");
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, W, H);
  ctx.fillStyle = "rgba(232,168,56,0.7)";
  ctx.font = "600 18px 'Cormorant Garamond', Georgia, serif";
  ctx.textAlign = "center";
  ctx.fillText(label || "Loading plates…", W / 2, H / 2);
}

// Mood-matched atmospheric FX per episode (hermitage petals, cosmic ocean stardust, golden radiance, battle embers)
const epNumInt = parseInt(EPISODE.id || "1", 10) || 1;
const fxMood =
  epNumInt === 2 ? "cosmic" :
  [3, 6, 13].includes(epNumInt) ? "divine" :
  [4, 5, 8, 9, 10, 11, 12].includes(epNumInt) ? "embers" :
  "petals";
let fxEnabled = true;

const dust = Array.from({ length: fxMood === "embers" ? 54 : 42 }, () => ({
  x: Math.random(),
  y: Math.random(),
  s: fxMood === "petals" ? (1.5 + Math.random() * 2.3) : (0.8 + Math.random() * 2.0),
  v: fxMood === "embers" ? (0.04 + Math.random() * 0.08) : (0.018 + Math.random() * 0.036),
  a: Math.random() * Math.PI * 2,
  hue: Math.random(),
}));

let lastTs = performance.now();
let platesReadyOnce = false;

function frame(now) {
  requestAnimationFrame(frame);
  const dt = Math.min(0.05, (now - lastTs) / 1000);
  lastTs = now;

  if (playing && !ended) {
    t += dt;
    if (t >= TOTAL) {
      t = TOTAL;
      playing = false;
      ended = true;
      katha.stop();
      btnPlay.textContent = "Play";
      document.body.classList.add("paused");
      document.body.classList.remove("idle");
      endCard.classList.add("show");
      dialogueEl.classList.add("hidden");
      onEpisodeFinished();
    }
    updateBeat(t);
  }

  // smooth transitions
  const k = 1 - Math.exp(-2.0 * dt);
  fade += (fadeTarget - fade) * (1 - Math.exp(-3.2 * dt));
  zoom += (zoomT - zoom) * k;
  panX += (panXT - panX) * k;
  panY += (panYT - panY) * k;

  // slow drift on zoom while holding a plate (alive feel)
  const drift = playing ? Math.sin(now * 0.00015) * 0.008 : 0;
  const zNow = zoom + drift;

  for (const d of dust) {
    d.y -= d.v * dt * 0.15;
    d.x += Math.sin(d.a + now * 0.0008) * 0.02 * dt;
    if (d.y < 0) {
      d.y = 1;
      d.x = Math.random();
    }
  }

  // ── draw ──
  ctx.fillStyle = "#07050c";
  ctx.fillRect(0, 0, W, H);

  const ea = loadPlate(plateA);
  const eb = loadPlate(plateB);
  const aOk = drawPlateCover(ea, zNow * 0.98, panX * 0.9, panY * 0.9, 1 - fade);
  const bOk = drawPlateCover(eb, zNow, panX, panY, fade);
  if (!aOk && !bOk) drawFallback("Loading cinematic plates…");
  else if (!platesReadyOnce && (aOk || bOk)) {
    platesReadyOnce = true;
    loader?.classList.add("done");
  }

  // Mood-matched atmospheric FX overlay
  if (fxEnabled) {
    ctx.save();
    if (fxMood === "divine") {
      const gRay = ctx.createRadialGradient(W * 0.5, H * 0.18, 10, W * 0.5, H * 0.3, Math.max(W, H) * 0.65);
      gRay.addColorStop(0, "rgba(245, 206, 98, 0.15)");
      gRay.addColorStop(1, "rgba(245, 206, 98, 0)");
      ctx.fillStyle = gRay;
      ctx.fillRect(0, 0, W, H);
    }
    for (const d of dust) {
      const px = d.x * W;
      const py = d.y * H;
      if (fxMood === "embers") {
        ctx.globalAlpha = 0.25 + 0.35 * Math.sin(d.a + now * 0.004);
        ctx.fillStyle = d.hue > 0.45 ? "#ff7a33" : "#f5c43d";
        ctx.beginPath(); ctx.arc(px, py, d.s, 0, Math.PI * 2); ctx.fill();
      } else if (fxMood === "cosmic") {
        ctx.globalAlpha = 0.2 + 0.3 * Math.abs(Math.sin(d.a + now * 0.002));
        ctx.fillStyle = d.hue > 0.5 ? "#93c5fd" : "#e8c547";
        ctx.beginPath(); ctx.arc(px, py, d.s, 0, Math.PI * 2); ctx.fill();
      } else if (fxMood === "petals") {
        ctx.globalAlpha = 0.17 + fade * 0.1;
        ctx.fillStyle = d.hue > 0.5 ? "#e8c547" : "#f29b50";
        ctx.beginPath(); ctx.ellipse(px, py, d.s * 1.3, d.s * 0.65, d.a + now * 0.0007, 0, Math.PI * 2); ctx.fill();
      } else {
        ctx.globalAlpha = 0.22 + fade * 0.12;
        ctx.fillStyle = "#f5d77a";
        ctx.beginPath(); ctx.arc(px, py, d.s, 0, Math.PI * 2); ctx.fill();
      }
    }
    ctx.restore();
  }

  // vignette
  const vig = 0.35 + (zoom - 1) * 0.4;
  const vg = ctx.createRadialGradient(W / 2, H / 2, Math.min(W, H) * 0.2, W / 2, H / 2, Math.max(W, H) * 0.75);
  vg.addColorStop(0, "rgba(7,5,12,0)");
  vg.addColorStop(1, `rgba(7,5,12,${Math.min(0.75, vig)})`);
  ctx.fillStyle = vg;
  ctx.fillRect(0, 0, W, H);

  // thin cinematic letterbox feel on very tall screens
  if (H / W > 0.75) {
    const bar = H * 0.04;
    ctx.fillStyle = "rgba(7,5,12,0.55)";
    ctx.fillRect(0, 0, W, bar);
    ctx.fillRect(0, H - bar, W, bar);
  }

  fillEl.style.width = `${(t / TOTAL) * 100}%`;
  timeEl.textContent = `${fmt(t)} / ${fmt(TOTAL)}`;
}

// ── UI ─────────────────────────────────────────────────────────
function syncVoiceBtn() {
  if (!btnVoice) return;
  btnVoice.textContent = katha.on ? "Voice ✓" : "Voice";
  btnVoice.setAttribute("aria-pressed", katha.on ? "true" : "false");
}

/** Start music without letting a gesture-blocked AudioContext stall playback. */
function startDroneSafe() {
  drone
    .start()
    .then(() => {
      btnMute.textContent = "Music ✓";
    })
    .catch(() => {});
  setTimeout(() => {
    if (playing && drone.ctx && drone.ctx.state === "suspended") showSoundHint();
  }, 700);
}

// ── Sound unlock hint (browsers that block audio without a tap on this page) ──
let soundHint = null;
function showSoundHint() {
  if (soundHint || !playing) return;
  soundHint = document.createElement("button");
  soundHint.type = "button";
  soundHint.className = "sound-hint";
  soundHint.textContent = "🔇 Tap for sound";
  document.body.appendChild(soundHint);
  const unlock = async (e) => {
    window.removeEventListener("pointerdown", unlock, true);
    window.removeEventListener("keydown", unlock, true);
    if (e.target === btnPlay) {
      soundHint?.remove();
      soundHint = null;
      return;
    }
    soundHint?.remove();
    soundHint = null;
    try {
      if (drone.ctx && drone.ctx.state === "suspended") await drone.ctx.resume();
      await drone.start();
      btnMute.textContent = "Music ✓";
    } catch {
      /* ok */
    }
    if (playing) {
      const b = EPISODE.beats[lastBeatIdx] || EPISODE.beats[0];
      if (b?.text || b?.audio) katha.speak(b.who || "Narrator", b.text || "", { audio: b.audio });
    }
  };
  window.addEventListener("pointerdown", unlock, true);
  window.addEventListener("keydown", unlock, true);
}
window.addEventListener("pix-audio-blocked", showSoundHint);

// ── Auto-hide chrome while playing ──
let idleTimer = 0;
function wake() {
  document.body.classList.remove("idle");
  clearTimeout(idleTimer);
  idleTimer = setTimeout(() => {
    if (playing && !document.querySelector(".player-bottom:hover, .player-top:hover")) document.body.classList.add("idle");
  }, 2500);
}
["pointermove", "pointerdown", "keydown", "touchstart"].forEach((ev) => window.addEventListener(ev, wake, { passive: true }));

btnPlay.addEventListener("click", async () => {
  if (ended) resetPlay();
  playing = !playing;
  btnPlay.textContent = playing ? "Pause" : "Play";
  document.body.classList.toggle("paused", !playing);
  wake();
  if (playing) {
    startDroneSafe();
    const b = EPISODE.beats[lastBeatIdx] || EPISODE.beats[0];
    if (b?.text || b?.audio) katha.speak(b.who || "Narrator", b.text || "", { audio: b.audio });
  } else {
    katha.stop();
  }
});

btnRestart.addEventListener("click", async () => {
  resetPlay();
  playing = true;
  btnPlay.textContent = "Pause";
  document.body.classList.remove("paused");
  wake();
  startDroneSafe();
  const b = EPISODE.beats[0];
  if (b?.text || b?.audio) katha.speak(b.who || "Narrator", b.text || "", { audio: b.audio });
  lastBeatIdx = 0;
});

btnReplay?.addEventListener("click", () => btnRestart.click());

btnMute.addEventListener("click", async () => {
  const on = await drone.toggle();
  btnMute.textContent = on ? "Music ✓" : "Music";
});

btnVoice?.addEventListener("click", () => {
  katha.setEnabled(!katha.on);
  syncVoiceBtn();
  if (katha.on && playing) {
    const b = EPISODE.beats[lastBeatIdx] || EPISODE.beats[0];
    if (b?.text || b?.audio) katha.speak(b.who || "Narrator", b.text || "", { audio: b.audio });
  }
});

trackEl.addEventListener("click", (e) => {
  const rect = trackEl.getBoundingClientRect();
  const u = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width));
  t = u * TOTAL;
  lastBeatIdx = -1;
  ended = false;
  endCard.classList.remove("show");
  katha.stop();
  updateBeat(t, { speak: playing });
});

// boot
applyBeat(0, { speak: false });
lastBeatIdx = 0;
syncVoiceBtn();
requestAnimationFrame(frame);
// hide loader after short wait even if plates slow
setTimeout(() => loader?.classList.add("done"), 1200);

const params = new URLSearchParams(location.search);
document.body.classList.add("paused");
// ?clean=1 hides all player chrome (used for video export)
if (params.get("clean") === "1") document.body.classList.add("clean");
if (params.get("auto") === "1") btnPlay.click();
wake();

// Space toggles play; ←/→ jump beats; M toggles music; K toggles Katha Companion
window.addEventListener("keydown", (e) => {
  if (e.target instanceof HTMLInputElement || e.target instanceof HTMLTextAreaElement) return;
  if (e.code === "Space" && !(e.target instanceof HTMLButtonElement)) {
    e.preventDefault();
    btnPlay.click();
  } else if (e.code === "ArrowRight") {
    seekToBeat(Math.min(EPISODE.beats.length - 1, Math.max(0, lastBeatIdx + 1)));
  } else if (e.code === "ArrowLeft") {
    seekToBeat(Math.max(0, lastBeatIdx - 1));
  } else if (e.key === "m" || e.key === "M") {
    btnMute?.click();
  } else if (e.key === "k" || e.key === "K") {
    toggleKathaDrawer();
  }
});

// ── Sacred Stuti / Key Verse Callouts (Devī Māhātmyam) ──
const KEY_VERSES = {
  "01": {
    title: "Mahāmāyā · Ch. 1.54–56",
    devanagari: "ज्ञानिनामपि चेतांसि देवी भगवती हि सा । बलादाकृष्य मोहाय महामाया प्रयच्छति ॥",
    iast: "Jñāninām api cetāṃsi devī bhagavatī hi sā · balād ākṛṣya mohāya mahāmāyā prayacchati",
    meaning: "She, the Blessed Goddess Mahāmāyā, draws even the minds of the wise into attachment — and when pleased, she herself grants liberation.",
  },
  "02": {
    title: "Brahmā's Yoga-nidrā Stuti · Ch. 1.73",
    devanagari: "त्वं स्वाहा त्वं स्वधा त्वं हि वषट्कारः स्वरात्मिका ।",
    iast: "Tvaṃ svāhā tvaṃ svadhā tvaṃ hi vaṣaṭkāraḥ svarātmikā",
    meaning: "You are the sacred offering, the eternal syllable, the power that sustains creation.",
  },
  "07": {
    title: "Aparājitā Stuti · Ch. 5.14–16",
    devanagari: "या देवी सर्वभूतेषु शक्तिरूपेण संस्थिता । नमस्तस्यै नमस्तस्यै नमस्तस्यै नमो नमः ॥",
    iast: "Yā devī sarva-bhūteṣu śakti-rūpeṇa saṃsthitā · namas tasyai namas tasyai namas tasyai namo namaḥ",
    meaning: "Salutations again and again to the Goddess who abides in all beings as Power, Peace, and Compassion.",
  },
  "13": {
    title: "Nārāyaṇī Stuti · Ch. 11.10",
    devanagari: "सर्वमङ्गलमाङ्गल्ये शिवे सर्वार्थसाधिके । शरण्ये त्र्यम्बके गौरि नारायणि नमोऽस्तु ते ॥",
    iast: "Sarva-maṅgala-māṅgalye śive sarvārtha-sādhike · śaraṇye tryambake gauri nārāyaṇi namo 'stu te",
    meaning: "O Auspiciousness of all auspiciousness, O Refuge of all beings, salutations to You, Nārāyaṇī.",
  },
};

const btnFx = document.getElementById("btn-fx");
btnFx?.addEventListener("click", () => {
  fxEnabled = !fxEnabled;
  btnFx.textContent = fxEnabled ? "FX ✓" : "FX";
  btnFx.setAttribute("aria-pressed", fxEnabled ? "true" : "false");
});

function seekToBeat(idx) {
  const b = EPISODE.beats[idx];
  if (!b) return;
  cancelNextCountdown();
  t = b.t;
  lastBeatIdx = -1;
  ended = false;
  endCard.classList.remove("show");
  katha.stop();
  updateBeat(t, { speak: playing });
  highlightKathaBeat(idx);
}

let nextTimer = null;
const btnNextEp = document.getElementById("btn-next-ep");
const nextCountdownEl = document.getElementById("next-countdown");
function cancelNextCountdown() {
  if (nextTimer) { clearInterval(nextTimer); nextTimer = null; }
  if (nextCountdownEl) nextCountdownEl.textContent = "";
}
btnReplay?.addEventListener("click", cancelNextCountdown);

function onEpisodeFinished() {
  const id = String(EPISODE.id).padStart(2, "0");
  try {
    const arr = JSON.parse(localStorage.getItem("mp_watched_v1") || "[]");
    if (!arr.includes(id)) { arr.push(id); localStorage.setItem("mp_watched_v1", JSON.stringify(arr)); }
  } catch { /* ignore */ }
  const curIdx = EPISODES.findIndex((e) => e.id === id);
  const nextEp = curIdx >= 0 ? EPISODES.slice(curIdx + 1).find((e) => e.status === "live" && e.play) : null;
  if (nextEp && btnNextEp) {
    const nextUrl = `${nextEp.play}&auto=1`;
    btnNextEp.href = nextUrl;
    btnNextEp.textContent = `Next: Ep ${nextEp.id} — ${nextEp.title} →`;
    btnNextEp.classList.remove("hidden");
    let left = 5;
    if (nextCountdownEl) nextCountdownEl.innerHTML = `Up next in <strong>${left}s</strong> · <button type="button" class="link-cancel" id="cancel-next">Cancel</button>`;
    document.getElementById("cancel-next")?.addEventListener("click", cancelNextCountdown);
    nextTimer = setInterval(() => {
      left -= 1;
      if (left <= 0) { cancelNextCountdown(); location.href = nextUrl; }
      else if (nextCountdownEl) { const s = nextCountdownEl.querySelector("strong"); if (s) s.textContent = `${left}s`; }
    }, 1000);
  }
}

const kathaDrawer = document.getElementById("katha-drawer");
const kathaBody = document.getElementById("katha-body");
const btnKatha = document.getElementById("btn-katha");
const btnKathaClose = document.getElementById("btn-katha-close");
let kathaLoaded = false;

function highlightKathaBeat(idx) {
  kathaBody?.querySelectorAll(".katha-beat").forEach((el) => {
    el.classList.toggle("active", Number(el.dataset.idx) === idx);
  });
}

async function loadKathaContent() {
  if (kathaLoaded || !kathaBody) return;
  kathaLoaded = true;
  const epId = String(EPISODE.id).padStart(2, "0");
  const epDir = (EPISODE.stillsDir || "").replace(/stills\/?$/, "");
  const titleEl = document.getElementById("katha-title");
  if (titleEl) titleEl.textContent = `Ep ${epId} · ${EPISODE.title}`;

  let castData = null, pbData = null;
  try { const r = await fetch(`${epDir}cast-sheet.json`); if (r.ok) castData = await r.json(); } catch {}
  try { const r = await fetch(`${epDir}plate-bible.json`); if (r.ok) pbData = await r.json(); } catch {}

  const verse = KEY_VERSES[epId];
  const verseHtml = verse ? `<div class="katha-sec katha-verse">
    <h3>Sacred Verse · ${verse.title}</h3>
    <p class="verse-deva">${verse.devanagari}</p>
    <p class="verse-iast">${verse.iast}</p>
    <p class="verse-mean">${verse.meaning}</p>
  </div>` : "";

  const ragaName = EPISODE.music?.raga || "puriyadhanashri";
  const ragaNote = EPISODE.music?.note || "Classical Hindustani tanpura and bansuri underscore.";
  const castItems = Array.isArray(castData?.cast)
    ? castData.cast
    : (castData?.cast && typeof castData.cast === "object"
        ? Object.keys(castData.cast).map((k) => ({ name: k.replace(/_/g, " & ").replace(/\b\w/g, (c) => c.toUpperCase()) }))
        : []);

  const srcRaw = pbData?.source_block || pbData?.sources || "";
  let srcHtml = "";
  if (typeof srcRaw === "string" && srcRaw.trim()) srcHtml = `<p class="katha-src">${srcRaw}</p>`;
  else if (srcRaw && typeof srcRaw === "object") {
    const rows = Object.entries(srcRaw)
      .filter(([, v]) => typeof v === "string" && v.trim())
      .slice(0, 6)
      .map(([k, v]) => `<li><strong>${k.replace(/_/g, " ")}:</strong> ${v}</li>`)
      .join("");
    if (rows) srcHtml = `<ul class="katha-src-list">${rows}</ul>`;
  }

  const beatsHtml = EPISODE.beats
    .map((b, i) => b.text ? `<button type="button" class="katha-beat${i === lastBeatIdx ? " active" : ""}" data-idx="${i}"><span class="kb-t">${fmt(b.t)}</span><span class="kb-txt">${b.text}</span></button>` : "")
    .join("");

  kathaBody.innerHTML = `
    ${verseHtml}
    <div class="katha-sec"><h3>Raga Underscore · ${ragaName}</h3><p>${ragaNote}</p></div>
    ${castItems.length ? `<div class="katha-sec"><h3>Cast in this Episode</h3><div class="katha-pills">${castItems.slice(0, 10).map((c) => `<span class="katha-pill">${c.name || c.id}</span>`).join("")}</div></div>` : ""}
    ${srcHtml ? `<div class="katha-sec"><h3>Classical Sources</h3>${srcHtml}</div>` : ""}
    <div class="katha-sec"><h3>Beat Transcript <small>(tap any line to jump)</small></h3><div class="katha-beats">${beatsHtml}</div></div>
  `;
  kathaBody.querySelectorAll(".katha-beat").forEach((btn) => {
    btn.addEventListener("click", () => seekToBeat(Number(btn.dataset.idx)));
  });
}

function toggleKathaDrawer(force) {
  if (!kathaDrawer) return;
  const open = typeof force === "boolean" ? force : !kathaDrawer.classList.contains("open");
  kathaDrawer.classList.toggle("open", open);
  kathaDrawer.setAttribute("aria-hidden", open ? "false" : "true");
  btnKatha?.setAttribute("aria-expanded", open ? "true" : "false");
  if (open) loadKathaContent();
}
btnKatha?.addEventListener("click", () => toggleKathaDrawer());
btnKathaClose?.addEventListener("click", () => toggleKathaDrawer(false));
