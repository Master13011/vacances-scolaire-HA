/*
 * Carte Lovelace « Vacances Scolaires ».
 * Chargée automatiquement par l'intégration (aucune ressource à ajouter).
 */

const CARD_TAG = "vacances-scolaires-card";
const EDITOR_TAG = "vacances-scolaires-card-editor";

const DEFAULTS = {
  show_image: true,
  show_status: true,
  show_name: true,
  show_countdown: true,
  show_dates: true,
  show_zone: true,
  text_position: "bottom",
  overlay: "soft",
  aspect_ratio: "16 / 9",
};

const IMAGES_URL = "/vacances_scolaires/images";

const TIMEZONES = {
  Guadeloupe: "America/Guadeloupe",
  Guyane: "America/Cayenne",
  Martinique: "America/Martinique",
  Mayotte: "Indian/Mayotte",
  "Nouvelle Calédonie": "Pacific/Noumea",
  Polynésie: "Pacific/Tahiti",
  "Polynésie française": "Pacific/Tahiti",
  Réunion: "Indian/Reunion",
  "Saint Pierre et Miquelon": "America/Miquelon",
  "Wallis et Futuna": "Pacific/Wallis",
};

function dataTimezone(attributes) {
  const locationTimezone = TIMEZONES[attributes.location] || "Europe/Paris";
  return locationTimezone === "Europe/Paris"
    ? TIMEZONES[attributes.zone] || "Europe/Paris"
    : locationTimezone;
}

// Couleur de repli (image absente) et du badge, par période
const ACCENTS = {
  toussaint: "#d9772b",
  noel: "#b83b3b",
  hiver: "#4b8fc4",
  printemps: "#5ba85b",
  ete: "#e8a825",
  ecole: "#4f72a8",
};

const TEXTS = {
  fr: {
    on_vacation: "En vacances",
    at_school: "École",
    back_in: (n) => (n === 1 ? "Reprise demain" : `Reprise dans ${n} jours`),
    starts_in: (n) => (n === 1 ? "Vacances demain" : `Vacances dans ${n} jours`),
    days_left: (n) => (n === 1 ? "Dernier jour" : `${n} jours restants`),
    range: (a, b) => `Du ${a} au ${b}`,
    unavailable: "Indisponible",
    missing: "Entité introuvable",
    default_name: "Vacances scolaires",
    months: ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
  },
  en: {
    on_vacation: "On holiday",
    at_school: "School",
    back_in: (n) => (n === 1 ? "Back tomorrow" : `Back in ${n} days`),
    starts_in: (n) => (n === 1 ? "Holidays tomorrow" : `Holidays in ${n} days`),
    days_left: (n) => (n === 1 ? "Last day" : `${n} days left`),
    range: (a, b) => `${a} – ${b}`,
    unavailable: "Unavailable",
    missing: "Entity not found",
    default_name: "School holidays",
    months: ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
  },
};

const LABELS = {
  fr: {
    entity: "Entité",
    name: "Nom (par défaut : la période)",
    show_image: "Image",
    show_status: "Badge d'état",
    show_name: "Nom de la période",
    show_countdown: "Compte à rebours",
    show_dates: "Dates",
    show_zone: "Zone et année",
    text_position: "Position du texte",
    overlay: "Voile sur l'image",
    aspect_ratio: "Format (vue Masonry uniquement)",
    tap_action: "Action au toucher",
    top: "Haut",
    bottom: "Bas",
    none: "Aucun",
    soft: "Léger",
    strong: "Fort",
  },
  en: {
    entity: "Entity",
    name: "Name (default: the period)",
    show_image: "Image",
    show_status: "Status badge",
    show_name: "Period name",
    show_countdown: "Countdown",
    show_dates: "Dates",
    show_zone: "Zone and year",
    text_position: "Text position",
    overlay: "Image overlay",
    aspect_ratio: "Aspect ratio (Masonry view only)",
    tap_action: "Tap action",
    top: "Top",
    bottom: "Bottom",
    none: "None",
    soft: "Soft",
    strong: "Strong",
  },
};

// Only the main sensor has an image; the Aujourd'hui / Demain sensors also have "en_vacances"
const isMainSensor = (id, stateObj) =>
  id.startsWith("sensor.vacances_scolaires_") &&
  String(stateObj?.attributes?.entity_picture || "").startsWith(IMAGES_URL);

const lang = (hass) => ((hass && (hass.locale?.language || hass.language)) || "fr").slice(0, 2) === "fr" ? "fr" : "en";

// --- dates ---------------------------------------------------------------------

const FR_MONTHS = TEXTS.fr.months;

/** Date from "28 mai 2025 à 22:00:00 UTC" (format of the start_date attribute). */
function parseFrenchDate(text) {
  const m = /^(\d{1,2}) (\S+) (\d{4}) à (\d{2}):(\d{2}):(\d{2})/.exec(text || "");
  const month = m ? FR_MONTHS.indexOf(m[2].toLowerCase()) : -1;
  if (month < 0) return null;
  return new Date(Date.UTC(+m[3], month, +m[1], +m[4], +m[5], +m[6]));
}

function readDate(iso, text) {
  const d = iso ? new Date(iso) : parseFrenchDate(text);
  return d && !Number.isNaN(d.getTime()) ? d : null;
}

/** Calendar parts of a date in a timezone. */
function partsIn(date, timeZone) {
  const out = {};
  for (const p of new Intl.DateTimeFormat("en-CA", {
    timeZone,
    hourCycle: "h23",
    year: "numeric",
    month: "numeric",
    day: "numeric",
    hour: "numeric",
    minute: "numeric",
    second: "numeric",
  }).formatToParts(date)) {
    out[p.type] = +p.value;
  }
  return out;
}

const dayNumber = (p) => Date.UTC(p.year, p.month - 1, p.day) / 86400000;

/** Today in the timezone; from 23:30:05 the next day counts (same rule as the sensors). */
function today(timeZone, now = new Date()) {
  const p = partsIn(now, timeZone);
  const late = p.hour * 3600 + p.minute * 60 + p.second >= 23 * 3600 + 30 * 60 + 5;
  return dayNumber(p) + (late ? 1 : 0);
}

// --- card -----------------------------------------------------------------------

class VacancesScolairesCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = null;
    this._hass = null;
    this._key = "";
  }

  static getConfigElement() {
    return document.createElement(EDITOR_TAG);
  }

  static getStubConfig(hass) {
    const entity = Object.keys(hass?.states || {}).find((id) => isMainSensor(id, hass.states[id]));
    return { entity: entity || "" };
  }

  setConfig(config) {
    if (!config || !config.entity) throw new Error("entity is required");
    this._config = { ...DEFAULTS, ...config };
    this._key = "";
    this._render();
  }

  set hass(hass) {
    this._hass = hass;
    this._render();
  }

  // Masonry view: height in units of 50 px
  getCardSize() {
    return 3;
  }

  // Sections view: the grid decides the size, the card adapts to it
  getGridOptions() {
    return { columns: 12, rows: 4, min_columns: 3, min_rows: 2 };
  }

  _model() {
    const c = this._config;
    const hass = this._hass;
    const t = TEXTS[lang(hass)];
    const stateObj = hass.states[c.entity];
    if (!stateObj) return { error: t.missing };
    if (stateObj.state === "unavailable" || stateObj.state === "unknown") {
      return { error: t.unavailable, image: this._image(stateObj) };
    }

    const a = stateObj.attributes;
    const tz = dataTimezone(a);
    const start = readDate(a.start_datetime, a.start_date);
    const end = readDate(a.end_datetime, a.end_date);
    const todayN = today(tz);
    const startN = start && dayNumber(partsIn(start, tz));
    const returnN = end && dayNumber(partsIn(end, tz));

    let onVacation = a.en_vacances;
    if (typeof onVacation !== "boolean") onVacation = start && end ? startN <= todayN && todayN < returnN : false;

    let countdown = "";
    if (start && end) {
      if (onVacation) countdown = t.back_in(returnN - todayN);
      else if (startN > todayN) countdown = t.starts_in(startN - todayN);
    } else if (onVacation && Number.isFinite(a.duration_days)) {
      countdown = t.days_left(a.duration_days);
    }

    let dates = "";
    if (start && end) {
      const fmt = new Intl.DateTimeFormat(hass.locale?.language || "fr", {
        timeZone: tz,
        weekday: "short",
        day: "numeric",
        month: "short",
      });
      // end is the day of the return to school: the last holiday is the day before
      dates = t.range(fmt.format(start), fmt.format(new Date(end.getTime() - 1)));
    }

    const image = this._image(stateObj);
    return {
      name: this._config.name || a.description || t.default_name,
      status: onVacation ? t.on_vacation : t.at_school,
      onVacation,
      countdown,
      dates,
      zone: [a.zone, a["année_scolaire"]].filter(Boolean).join(" · "),
      image,
      period: (/\/([a-z]+)\.webp/.exec(image) || [])[1] || "ecole",
    };
  }

  _image(stateObj) {
    return stateObj.attributes.entity_picture || `${IMAGES_URL}/ecole.webp`;
  }

  _render() {
    if (!this._config || !this._hass) return;
    const m = this._model();
    const key = JSON.stringify([this._config, m]);
    if (key === this._key) return;
    this._key = key;

    const c = this._config;
    const esc = (s) => String(s).replace(/[&<>"]/g, (ch) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[ch]);
    const accent = ACCENTS[m.period] || ACCENTS.ecole;
    const showImage = c.show_image && m.image;

    const lines = m.error
      ? `<div class="name">${esc(m.error)}</div>`
      : [
          c.show_status && `<div class="status"><span>${esc(m.status)}</span></div>`,
          c.show_name && `<div class="name">${esc(m.name)}</div>`,
          c.show_countdown && m.countdown && `<div class="countdown">${esc(m.countdown)}</div>`,
          c.show_dates && m.dates && `<div class="dates">${esc(m.dates)}</div>`,
          c.show_zone && m.zone && `<div class="zone">${esc(m.zone)}</div>`,
        ]
          .filter(Boolean)
          .join("");

    this.shadowRoot.innerHTML = `
      <style>${STYLE}</style>
      <ha-card class="${c.text_position === "top" ? "top" : "bottom"} overlay-${esc(c.overlay)} ${m.error ? "error" : ""}"
        style="--accent:${accent};--ratio:${esc(c.aspect_ratio)}" tabindex="0" role="button">
        <div class="frame">
          ${showImage ? `<img src="${esc(m.image)}" alt="" decoding="async" draggable="false">` : ""}
          <div class="shade"></div>
          <div class="content">${lines}</div>
        </div>
      </ha-card>`;

    const card = this.shadowRoot.querySelector("ha-card");
    const img = this.shadowRoot.querySelector("img");
    if (img) img.addEventListener("error", () => img.remove());
    card.addEventListener("click", () => this._fire("tap"));
    card.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        this._fire("tap");
      }
    });
  }

  _fire(action) {
    this.dispatchEvent(
      new CustomEvent("hass-action", {
        bubbles: true,
        composed: true,
        detail: {
          config: { entity: this._config.entity, tap_action: this._config.tap_action || { action: "more-info" } },
          action,
        },
      })
    );
  }
}

/*
 * Mise en page : la carte s'adapte à SA taille (container queries), pas à celle de
 * l'écran. De la plus petite à la plus grande, on retire d'abord la zone, puis les
 * dates, puis le badge, puis le compte à rebours ; le nom de la période reste.
 */
const STYLE = `
  :host { display: block; height: 100%; }
  ha-card {
    position: relative;
    display: block;
    box-sizing: border-box;
    width: 100%;
    height: 100%;
    min-height: 72px;
    overflow: hidden;
    cursor: pointer;
    background: var(--accent);
    color: #fff;
    border: none;
    -webkit-tap-highlight-color: transparent;
  }
  /* Masonry : pas de hauteur imposée, le format s'applique. Sections : la grille décide. */
  ha-card { aspect-ratio: var(--ratio); }
  ha-card:focus-visible { outline: 2px solid var(--primary-color, #03a9f4); outline-offset: -2px; }

  .frame {
    position: absolute;
    inset: 0;
    container-type: size;
    container-name: vs;
  }
  img {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    object-fit: cover;
    object-position: center;
    transition: transform .4s ease;
  }
  ha-card:hover img { transform: scale(1.03); }
  .shade { position: absolute; inset: 0; pointer-events: none; }
  .bottom .shade { background: linear-gradient(to top, rgba(0,0,0,var(--o, .6)) 0%, rgba(0,0,0,calc(var(--o, .6) * .5)) 40%, transparent 75%); }
  .top .shade { background: linear-gradient(to bottom, rgba(0,0,0,var(--o, .6)) 0%, rgba(0,0,0,calc(var(--o, .6) * .5)) 40%, transparent 75%); }
  .overlay-none .shade { display: none; }
  .error img { filter: grayscale(1) brightness(.45); }
  .overlay-soft { --o: .6; }
  .overlay-strong { --o: .85; }

  .content {
    position: absolute;
    left: 0; right: 0;
    display: flex;
    flex-direction: column;
    gap: clamp(1px, 1.2cqmin, 6px);
    padding: clamp(8px, 4cqmin, 24px);
    min-width: 0;
    text-shadow: 0 1px 3px rgba(0,0,0,.55);
  }
  .bottom .content { bottom: 0; }
  .top .content { top: 0; }
  .error .content { top: 50%; bottom: auto; transform: translateY(-50%); text-align: center; }

  .content > * { min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .status span {
    display: inline-block;
    max-width: 100%;
    padding: .15em .7em;
    border-radius: 999px;
    background: var(--accent);
    font-size: clamp(10px, 3.2cqmin, 14px);
    font-weight: 600;
    letter-spacing: .02em;
    text-shadow: none;
    overflow: hidden;
    text-overflow: ellipsis;
    vertical-align: top;
  }
  .name {
    font-size: clamp(13px, min(7cqw, 13cqh), 38px);
    font-weight: 700;
    line-height: 1.15;
    /* 2 lignes plutôt qu'un nom coupé */
    white-space: normal;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
  }
  .countdown {
    font-size: clamp(12px, min(4.2cqw, 8cqh), 22px);
    font-weight: 600;
  }
  .dates, .zone {
    font-size: clamp(11px, min(3.4cqw, 6.5cqh), 16px);
    opacity: .92;
  }
  .zone { opacity: .8; }

  /* Carte haute : le nom peut prendre une ligne de plus */
  @container vs (min-height: 320px) {
    .name { -webkit-line-clamp: 3; }
  }

  /* Hauteur : on retire ce qui ne tient plus */
  @container vs (max-height: 189px) { .zone { display: none; } }
  @container vs (max-height: 149px) { .dates { display: none; } }
  @container vs (max-height: 119px) { .status { display: none; } }
  @container vs (max-height: 89px)  { .countdown { display: none; } }

  /* Largeur : idem pour les cartes étroites */
  @container vs (max-width: 239px) { .zone { display: none; } }
  @container vs (max-width: 189px) { .dates { display: none; } }
  @container vs (max-width: 139px) { .status { display: none; } }
  @container vs (max-width: 159px) { .countdown { display: none; } }
`;

class VacancesScolairesCardEditor extends HTMLElement {
  constructor() {
    super();
    this._config = {};
    this._hass = null;
  }

  setConfig(config) {
    this._config = { ...DEFAULTS, ...config };
    this._update();
  }

  set hass(hass) {
    this._hass = hass;
    this._update();
  }

  _schema(l) {
    const opt = (values) => values.map((v) => ({ value: v, label: l[v] || v }));
    return [
      { name: "entity", required: true, selector: { entity: { domain: "sensor", integration: "vacances_scolaires" } } },
      { name: "name", selector: { text: {} } },
      {
        type: "grid",
        name: "",
        schema: [
          { name: "show_image", selector: { boolean: {} } },
          { name: "show_status", selector: { boolean: {} } },
          { name: "show_name", selector: { boolean: {} } },
          { name: "show_countdown", selector: { boolean: {} } },
          { name: "show_dates", selector: { boolean: {} } },
          { name: "show_zone", selector: { boolean: {} } },
        ],
      },
      {
        type: "grid",
        name: "",
        schema: [
          { name: "text_position", selector: { select: { mode: "dropdown", options: opt(["bottom", "top"]) } } },
          { name: "overlay", selector: { select: { mode: "dropdown", options: opt(["none", "soft", "strong"]) } } },
        ],
      },
      {
        name: "aspect_ratio",
        selector: {
          select: {
            mode: "dropdown",
            options: ["21 / 9", "16 / 9", "3 / 2", "4 / 3", "1 / 1"].map((v) => ({ value: v, label: v.replace(" / ", ":") })),
          },
        },
      },
      { name: "tap_action", selector: { ui_action: {} } },
    ];
  }

  _update() {
    if (!this._hass) return;
    if (!this._form) {
      this._form = document.createElement("ha-form");
      this._form.addEventListener("value-changed", (ev) => {
        ev.stopPropagation();
        this._config = ev.detail.value;
        this.dispatchEvent(new CustomEvent("config-changed", { detail: { config: this._config }, bubbles: true, composed: true }));
      });
      this.appendChild(this._form);
    }
    const l = LABELS[lang(this._hass)];
    this._form.hass = this._hass;
    this._form.data = this._config;
    this._form.schema = this._schema(l);
    this._form.computeLabel = (s) => l[s.name] || s.name;
  }
}

customElements.define(CARD_TAG, VacancesScolairesCard);
customElements.define(EDITOR_TAG, VacancesScolairesCardEditor);

window.customCards = window.customCards || [];

window.customCards.push({
  type: CARD_TAG,
  name: "Vacances Scolaires",
  description: "Image, période, compte à rebours et dates des vacances scolaires.",
  preview: true,

  getEntitySuggestion: (hass, entityId) => {
    if (!isMainSensor(entityId, hass.states[entityId])) return null;

    return {
      config: {
        type: `custom:${CARD_TAG}`,
        entity: entityId,
      },
    };
  },
});
