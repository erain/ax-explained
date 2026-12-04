"""Client-side JavaScript engine for AX Explained (zero innerHTML / strict DOM APIs)."""

APP_JS = r"""(() => {
const DATA = window.__AX_DATA__;
const W = DATA.wire;
const DD = DATA.deepDive;
const LAB = DATA.gkeLab;

const SPEC = W.spec;
const LESSONS = W.lessons;
const VERSIONS = W.versions;
const TM_SINCE = W.tmSince;
const TM = W.tm;
const WHATS_NEXT = W.whatsNext;
const GROUP_HEAD = W.groupHead;
const RISKS = W.risks;
const PLAIN = W.plain;

const $ = (s, r = document) => r.querySelector(s);
const NS = "http://www.w3.org/2000/svg";
const svgEl = (tag, attrs = {}) => {
  const e = document.createElementNS(NS, tag);
  for (const k in attrs) e.setAttribute(k, String(attrs[k]));
  return e;
};
const safeHref = (u) => {
  const s = String(u || "");
  if (s.startsWith("#") || s.startsWith("https://") || s.startsWith("http://")) return s;
  return "#";
};
const escXml = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

// Safely build HTML elements with zero innerHTML.
function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  if (attrs) {
    for (const [k, v] of Object.entries(attrs)) {
      if (v === undefined || v === null || v === false) continue;
      if (k === "class") node.className = String(v);
      else if (k === "text") node.textContent = String(v);
      else if (k === "href") node.setAttribute("href", safeHref(v));
      else if (k === "disabled") node.disabled = !!v;
      else if (k === "hidden") node.hidden = !!v;
      else if (k === "open") node.open = !!v;
      else if (k.startsWith("data-")) node.setAttribute(k, String(v));
      else node.setAttribute(k, String(v));
    }
  }
  for (const ch of children.flat()) {
    if (ch === undefined || ch === null || ch === false) continue;
    if (typeof ch === "string" || typeof ch === "number") node.appendChild(document.createTextNode(String(ch)));
    else node.appendChild(ch);
  }
  return node;
}

// Parse static/generated SVG strings via XML DOMParser (never innerHTML).
const svgParser = new DOMParser();
function parseSvgGroup(innerXml) {
  const doc = svgParser.parseFromString(`<svg xmlns="${NS}">${innerXml}</svg>`, "image/svg+xml");
  const frag = document.createDocumentFragment();
  for (const child of Array.from(doc.documentElement.childNodes)) {
    frag.appendChild(document.importNode(child, true));
  }
  return frag;
}
function parseFullSvg(svgXml) {
  const doc = svgParser.parseFromString(svgXml, "image/svg+xml");
  return document.importNode(doc.documentElement, true);
}

// Lightweight inline markdown renderer (**bold**, *italic*, and `code`) using safe DOM nodes.
function appendFormattedText(parent, text) {
  const re = /(\*\*[^*]+\*\*|`[^`]+`|(?:^|[\s(])\*[^*\s](?:[^*\n]*[^*\s])?\*(?=[\s).,!?:;]|$))/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    let tok = m[0], idx = m.index;
    if (!tok.startsWith("**") && !tok.startsWith("`") && !tok.startsWith("*")) {
      // Preserve leading whitespace/paren before *italic*
      idx += 1;
      tok = tok.slice(1);
    }
    if (idx > last) parent.appendChild(document.createTextNode(text.slice(last, idx)));
    if (tok.startsWith("**")) {
      const s = el("strong");
      appendFormattedText(s, tok.slice(2, -2));
      parent.appendChild(s);
    } else if (tok.startsWith("`")) {
      parent.appendChild(el("code", null, tok.slice(1, -1)));
    } else {
      const em = el("em");
      appendFormattedText(em, tok.slice(1, -1));
      parent.appendChild(em);
    }
    last = re.lastIndex;
  }
  if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
}

// ── Syntax Highlighters (safe DOM builders, zero innerHTML) ──
const KW_SETS = {
  go: new Set(["package", "import", "func", "return", "if", "else", "for", "range", "switch", "case", "default", "select", "go", "defer", "type", "struct", "interface", "map", "chan", "var", "const", "nil", "true", "false", "break", "continue"]),
  proto: new Set(["syntax", "package", "import", "option", "message", "enum", "service", "rpc", "returns", "repeated", "reserved", "to", "map", "oneof", "optional"]),
  sql: new Set(["CREATE", "TABLE", "INDEX", "IF", "NOT", "EXISTS", "PRIMARY", "KEY", "DEFAULT", "CHECK", "IN", "ON", "DESC", "ASC", "SELECT", "FROM", "WHERE", "AND", "OR", "INSERT", "INTO", "VALUES", "UPDATE", "SET", "DELETE", "NULL"]),
  bash: new Set(["export", "if", "then", "else", "fi", "for", "in", "do", "done", "set", "cat", "echo", "sleep", "kill", "cd"]),
  promql: new Set(["by", "without", "on", "ignoring", "group_left", "group_right", "and", "or", "unless"]),
};
const TYPE_SETS = {
  go: new Set(["string", "int", "int32", "int64", "uint64", "float64", "bool", "byte", "error", "any", "context", "Context", "Duration", "Time"]),
  proto: new Set(["string", "int32", "int64", "uint64", "bool", "bytes", "float", "double"]),
  sql: new Set(["text", "jsonb", "timestamptz", "interval", "int4"]),
  promql: new Set(["histogram_quantile", "rate", "irate", "sum", "avg", "max", "min", "count"]),
};

function highlightCodeTo(pre, code, lang) {
  pre.replaceChildren();
  const l = (lang || "").toLowerCase();
  const kws = KW_SETS[l] || new Set();
  const types = TYPE_SETS[l] || new Set();
  const lines = String(code).split("\n");

  lines.forEach((line, li) => {
    if (li > 0) pre.appendChild(document.createTextNode("\n"));
    // Whole-line comments
    if ((l === "go" || l === "proto") && /^\s*\/\//.test(line)) {
      pre.appendChild(el("span", { class: "syn-cmt" }, line));
      return;
    }
    if ((l === "bash" || l === "yaml" || l === "promql") && /^\s*#/.test(line)) {
      pre.appendChild(el("span", { class: "syn-cmt" }, line));
      return;
    }
    if (l === "sql" && /^\s*--/.test(line)) {
      pre.appendChild(el("span", { class: "syn-cmt" }, line));
      return;
    }

    // YAML key highlighting
    if (l === "yaml") {
      const ym = /^(\s*-?\s*)([A-Za-z0-9_./-]+)(:)(.*)$/.exec(line);
      if (ym) {
        if (ym[1]) pre.appendChild(document.createTextNode(ym[1]));
        pre.appendChild(el("span", { class: "syn-kw" }, ym[2]));
        pre.appendChild(document.createTextNode(ym[3]));
        tokenizeInline(pre, ym[4], l, kws, types);
        return;
      }
    }
    tokenizeInline(pre, line, l, kws, types);
  });
}

function tokenizeInline(parent, text, lang, kws, types) {
  // Split out trailing inline comment first (avoiding :// URLs)
  let main = text, comment = "";
  const cmtRe = (lang === "go" || lang === "proto") ? /(^|\s)(\/\/.*)$/ : (lang === "sql" ? /(^|\s)(--.*)$/ : /(^|\s)(#.*)$/);
  const cm = cmtRe.exec(text);
  if (cm && !text.slice(0, cm.index).includes('"') && !text.slice(0, cm.index).includes("'")) {
    main = text.slice(0, cm.index + cm[1].length);
    comment = cm[2];
  }

  const tokRe = /("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|`[^`]*`|\b[A-Za-z_][A-Za-z0-9_]*\b|\b\d+(?:\.\d+)?(?:ms|s|m|h|Gi|Mi|Ki)?\b)/g;
  let last = 0, m;
  while ((m = tokRe.exec(main)) !== null) {
    if (m.index > last) parent.appendChild(document.createTextNode(main.slice(last, m.index)));
    const t = m[0];
    if (t.startsWith('"') || t.startsWith("'") || t.startsWith("`")) {
      parent.appendChild(el("span", { class: "syn-str" }, t));
    } else if (/^\d/.test(t)) {
      parent.appendChild(el("span", { class: "syn-num" }, t));
    } else if (kws.has(t) || (lang === "sql" && kws.has(t.toUpperCase()))) {
      parent.appendChild(el("span", { class: "syn-kw" }, t));
    } else if (types.has(t)) {
      parent.appendChild(el("span", { class: "syn-type" }, t));
    } else if (main[tokRe.lastIndex] === "(" && lang !== "yaml") {
      parent.appendChild(el("span", { class: "syn-fn" }, t));
    } else {
      parent.appendChild(document.createTextNode(t));
    }
    last = tokRe.lastIndex;
  }
  if (last < main.length) parent.appendChild(document.createTextNode(main.slice(last)));
  if (comment) parent.appendChild(el("span", { class: "syn-cmt" }, comment));
}

function appendJsonHighlighted(pre, obj) {
  pre.replaceChildren();
  const s = JSON.stringify(obj, null, 2);
  const re = /("(?:\\.|[^"\\])*")(\s*:)?|\b(true|false|null)\b|(-?\b\d+(?:\.\d+)?(?:e[+-]?\d+)?\b)/gi;
  let last = 0, m;
  while ((m = re.exec(s)) !== null) {
    if (m.index > last) pre.appendChild(document.createTextNode(s.slice(last, m.index)));
    if (m[1]) {
      pre.appendChild(el("span", { class: m[2] ? "k" : "s" }, m[1]));
      if (m[2]) pre.appendChild(document.createTextNode(m[2]));
    } else if (m[3]) {
      pre.appendChild(el("span", { class: "l" }, m[3]));
    } else {
      pre.appendChild(el("span", { class: "n" }, m[4]));
    }
    last = re.lastIndex;
  }
  if (last < s.length) pre.appendChild(document.createTextNode(s.slice(last)));
}

// ── Shared Mode State ──
const appState = {
  mode: "wire", // "wire" | "deep-dive" | "gke-lab"
  ddId: DD.sections[0].id,
  labId: LAB.steps[0].id,
  labDone: new Set(),
};

// Load non-sensitive GKE Lab step checklist progress from localStorage
try {
  const saved = JSON.parse(localStorage.getItem("ax-explained:gke-lab-done") || "[]");
  if (Array.isArray(saved)) saved.forEach((id) => { if (typeof id === "string") appState.labDone.add(id); });
} catch {}
function saveLabDone() {
  try { localStorage.setItem("ax-explained:gke-lab-done", JSON.stringify([...appState.labDone])); } catch {}
}

// ── Wire Studio Helpers & 3D Isometric Models ──
const KIND = {
  req: "gRPC / CLI Request",
  res: "gRPC Response",
  sql: "PostgreSQL (pgx)",
  sub: "Agent Substrate RPC",
  http: "HTTP / mTLS",
  host: "Local / Exec",
  note: "Telemetry / Volume",
  err: "Guardrail / Error",
};

const methodOf = (m) => {
  if (m.method) return m.method;
  const j = m.json || {};
  if (j.grpc) return j.grpc.replace("ax.v1alpha1.AX/", "AX/").replace("ateenv.v1alpha.ProcessService/", "Process/");
  if (j.rpc) return j.rpc.replace("substrate.ateapi.v1.Control/", "Substrate/").replace("ate.api.v1.Control/", "Substrate/");
  if (j.sql) return "SQL " + j.sql.trim().split(/\s+/)[0];
  if (j.command) return j.command.split(" ").slice(0, 3).join(" ");
  if (j.request && typeof j.request === "string") {
    const p = j.request.split(" ");
    if (p[1] && p[1].startsWith("http")) {
      try { const u = new URL(p[1]); return p[0] + " " + u.pathname + u.search; } catch {}
    }
    return p.slice(0, 2).join(" ");
  }
  if (j.status && typeof j.status === "string" && j.status.length <= 28) return j.status;
  if (j.code) return "Error: " + j.code;
  if (j.eventName) return j.eventName;
  return (m.info || "").split("·")[0].trim().slice(0, 28) || m.kind;
};

const C30 = 0.866, S30 = 0.5;
const P = (x, y, z) => [(x - y) * C30, (x + y) * S30 - z];
const pts = (a) => a.map((p) => p[0].toFixed(1) + "," + p[1].toFixed(1)).join(" ");
const poly = (a, cls) => `<polygon points="${pts(a)}" class="${cls}"/>`;
const mtx = (a, b, c, d, o) => `matrix(${a},${b},${c},${d},${o[0].toFixed(1)},${o[1].toFixed(1)})`;
const faceL = (b, inner) => `<g transform="${mtx(C30, S30, 0, 1, P(b.x, b.y + b.d, b.z + b.h))}">${inner}</g>`;
const faceR = (b, inner) => `<g transform="${mtx(C30, -S30, 0, 1, P(b.x + b.w, b.y + b.d, b.z + b.h))}">${inner}</g>`;
const faceT = (b, inner) => `<g transform="${mtx(C30, S30, -C30, S30, P(b.x, b.y, b.z + b.h))}">${inner}</g>`;
function box(x, y, z, w, d, h, extra = "") {
  const b = { x, y, z, w, d, h };
  const t = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)];
  const r = [P(x + w, y, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x + w, y, z + h)];
  const l = [P(x, y + d, z), P(x + w, y + d, z), P(x + w, y + d, z + h), P(x, y + d, z + h)];
  b.svg = `<g class="bx ${extra}">${poly(l, "fl")}${poly(r, "fr")}${poly(t, "ft")}</g>`;
  return b;
}
const shadow = (rx) => `<ellipse cx="0" cy="${(rx * 0.08).toFixed(1)}" rx="${rx}" ry="${(rx * 0.56).toFixed(1)}" class="shd"/>`;

const MODELS = {
  server(a) {
    const w = 46, n = 3, h = 13, g = 4; let o = shadow(46);
    for (let i = 0; i < n; i++) {
      const b = box(-w / 2, -w / 2, i * (h + g), w, w, h, i === n - 1 ? "lit" : "");
      o += b.svg + faceL(b, `<circle cx="6" cy="${h / 2}" r="2" class="led"/><circle cx="12" cy="${h / 2}" r="2" class="led2"/><path d="M19 ${h / 2}h${w - 25}" class="ln"/>`) + faceR(b, `<path d="M6 4.5h${w - 12}M6 8.5h${w - 12}" class="ln"/>`);
      if (i === n - 1 && a.mono) o += faceT(b, `<text x="${w / 2}" y="${w / 2 + 5}" text-anchor="middle" class="mono3">${escXml(a.mono)}</text>`);
    }
    return o;
  },
  postgres() {
    const w = 44, n = 3, h = 11, g = 3; let o = shadow(44);
    for (let i = 0; i < n; i++) {
      const b = box(-w / 2, -w / 2, i * (h + g), w, w, h, i === n - 1 ? "lit" : "");
      o += b.svg + faceL(b, `<circle cx="7" cy="${h / 2}" r="2" class="led"/><path d="M14 ${h / 2}h${w - 20}" class="ln"/>`) + faceR(b, `<rect x="8" y="3" width="${w - 16}" height="5" rx="2" class="ln2"/>`);
      if (i === n - 1) o += faceT(b, `<text x="${w / 2}" y="${w / 2 + 5}" text-anchor="middle" class="mono3">PG</text>`);
    }
    return o;
  },
  ateapi() {
    let o = shadow(52);
    const w = 54;
    for (let i = 0; i < 2; i++) {
      const b = box(-w / 2, -w / 2, i * 16, w, w, 10, i === 1 ? "lit" : "");
      o += b.svg + faceL(b, `<circle cx="7" cy="5" r="2" class="led"/><path d="M14 5h${w - 20}" class="ln"/>`) + faceR(b, `<path d="M8 5h${w - 16}" class="ln"/>`);
      if (i === 1) o += faceT(b, `<rect x="10" y="10" width="34" height="34" rx="3" class="core"/><text x="27" y="31" text-anchor="middle" class="mono3">ATE</text>`);
    }
    return o;
  },
  runner() {
    let o = shadow(54);
    const b = box(-29, -29, 0, 58, 58, 34, "lit");
    o += b.svg + faceT(b, `<rect x="5" y="5" width="48" height="48" rx="3" class="pit"/><rect x="12" y="12" width="34" height="34" rx="2" class="core"/>`) + faceL(b, `<text x="29" y="21" text-anchor="middle" class="mono3">PID 1</text>`) + faceR(b, `<path d="M8 10h22M8 16h30M8 22h16" class="code"/>`);
    return o;
  },
  tile(a) {
    const w = 46, h = 12, g = 4; let o = shadow(44);
    for (let i = 0; i < 2; i++) {
      const b = box(-w / 2, -w / 2, i * (h + g), w, w, h);
      o += b.svg + faceL(b, `<circle cx="6" cy="${h / 2}" r="2" class="led"/><path d="M13 ${h / 2}h${w - 19}" class="ln"/>`);
      if (i === 1) o += faceT(b, `<text x="${w / 2}" y="${w / 2 + 5}" text-anchor="middle" class="mono3">${escXml(a.mono || "")}</text>`);
    }
    return o;
  },
  host() {
    let o = shadow(52);
    const base = box(-28, -22, 0, 56, 44, 5);
    o += base.svg + faceT(base, `<rect x="16" y="8" width="34" height="22" rx="2" class="kbd"/><rect x="26" y="33" width="14" height="7" rx="1.5" class="kbd"/>`);
    const scr = box(-28, -22, 5, 3, 44, 38);
    o += scr.svg + faceR(scr, `<rect x="3" y="3" width="38" height="31" rx="2" class="scr"/><path d="M8 11h16M8 17h24M8 23h12" class="code"/>`);
    return o;
  },
  llm() {
    let o = shadow(50);
    const pins = [];
    for (let i = -20; i <= 16; i += 9) pins.push(box(-3 + i + 3, 26, 1, 4, 6, 3, "pin"), box(26, i, 1, 6, 4, 3, "pin"));
    for (let i = -20; i <= 16; i += 9) pins.push(box(-30, i, 1, 4, 4, 3, "pin"), box(i, -30, 1, 4, 4, 3, "pin"));
    o += pins.filter((b) => b.x < -26 || b.y < -26).map((b) => b.svg).join("");
    const base = box(-26, -26, 0, 52, 52, 8);
    o += base.svg;
    o += pins.filter((b) => !(b.x < -26 || b.y < -26)).map((b) => b.svg).join("");
    const die = box(-15, -15, 8, 30, 30, 6);
    o += die.svg + faceT(die, `<path d="M15 4 Q16.5 13.5 26 15 Q16.5 16.5 15 26 Q13.5 16.5 4 15 Q13.5 13.5 15 4Z" class="spark"/>`);
    return o;
  },
  user() {
    return shadow(24) + `<path d="M-15 0 L-13 -30 A13 7.5 0 0 1 13 -30 L15 0 A15 8.6 0 0 1 -15 0Z" class="fr"/><path d="M0 8.6 A15 8.6 0 0 1 -15 0 L-13 -30 A13 7.5 0 0 0 0 -22.5Z" class="fl"/><ellipse cx="0" cy="-30" rx="13" ry="7.5" class="ft"/><circle cx="0" cy="-49" r="11" class="ft"/><path d="M-6 -55a7 7 0 0 1 9 -3" class="hl"/>`;
  },
  key() {
    let o = shadow(42);
    const b = box(-24, -24, 0, 48, 48, 38);
    o += b.svg + faceL(b, `<circle cx="24" cy="15" r="5" class="scr"/><path d="M21.5 18 L20 28 H28 L26.5 18Z" class="scr"/>`) + faceR(b, `<path d="M6 8h36M6 14h36M6 20h24" class="ln"/>`) + faceT(b, `<text x="24" y="28" text-anchor="middle" class="mono3">GCS</text>`);
    return o;
  },
  gateway() {
    let o = shadow(58);
    const w = 62;
    for (let i = 0; i < 3; i++) {
      const b = box(-w / 2, -w / 2, i * 14, w, w, 6, i === 2 ? "lit" : "");
      if (i) o += box(-w / 2 + 4, -w / 2 + 4, i * 14 - 8, 4, 4, 8, "pin").svg + box(w / 2 - 8, w / 2 - 8, i * 14 - 8, 4, 4, 8, "pin").svg;
      o += b.svg;
      if (i === 2) o += faceT(b, `<rect x="15" y="15" width="32" height="32" rx="3" class="core"/><rect x="24" y="24" width="14" height="14" rx="2" class="spark"/>`);
    }
    return o;
  },
};

const textW = (s, px, mono) => String(s).length * px * (mono ? 0.6 : 0.52);
function layoutActor(a) {
  const kind = a.icon || "server";
  const mdl = (MODELS[kind] || MODELS.server)(a);
  const K = 1.38;
  const [front, top0] = { server: [30, -70], postgres: [28, -64], ateapi: [32, -62], runner: [34, -62], tile: [30, -52], host: [33, -68], llm: [32, -34], user: [16, -61], key: [28, -64], gateway: [38, -69] }[kind] || [30, -70];
  const half = K * ({ server: 41, postgres: 40, ateapi: 46, runner: 51, tile: 42, host: 44, llm: 50, user: 25, key: 42, gateway: 55 }[kind] || 42);
  const mh = (front - top0) * K, total = mh + 46;
  const groundY = a.y - total / 2 - top0 * K;
  const labelY = groundY + front * K + 22, subY = labelY + 18;
  const lw = Math.max(half * 2, textW(a.label, 18.5), textW(a.sub, 13, true));
  return Object.assign(a, {
    _k: K, _m: mdl, _gy: groundY, _ly: labelY, _sy: subY,
    ex: a.x, ey: groundY + (front + top0) / 2 * K, hw: half + 4, hh: mh / 2 + 4,
    bx0: a.x - lw / 2, bx1: a.x + lw / 2, by0: a.y - total / 2, by1: subY + 6,
  });
}

// ── Wire Studio State ──
const st = {
  version: SPEC, lesson: LESSONS[0], idx: -1, playing: false, speed: 1,
  view: "network", selected: null, done: new Set(), seen: new Set(), timer: null,
};
const vIdx = (v) => VERSIONS.findIndex(([x]) => x === v);
const atVersion = (l, ver) => {
  if (ver === SPEC) return l;
  const since = TM_SINCE[l.id];
  if (since && vIdx(ver) < vIdx(since)) {
    const baseActors = l.actors || (l.variants && l.variants[0].actors) || [];
    const baseZones = l.zones || (l.variants && l.variants[0].zones) || [];
    return Object.assign({}, l, {
      absent: since, variants: undefined, actors: baseActors, zones: baseZones,
      steps: [{ title: "Not in this era", desc: `${l.code} arrived in ${since}. Advance the Architecture Era timeline to inspect it.`, msgs: [] }],
    });
  }
  const o = (TM[l.id] || {})[ver];
  return o ? Object.assign({}, l, o, { id: l.id, tmDiff: o.diff }) : Object.assign({}, l, { tmSame: true });
};
const variantOf = {};
const resolve = (l, vid) => {
  l = atVersion(l, st.version);
  const vs = l.variants || [], v = vs.find((x) => x.id === vid) || vs[0];
  return v ? Object.assign({}, l, v, { id: l.id, vid: v.id }) : l;
};
const isNarrow = () => matchMedia("(max-width:640px)").matches;
const portrait = (L) => {
  if (!isNarrow()) return L;
  const cols = [];
  [...L.actors].sort((a, b) => a.x - b.x).forEach((a) => {
    const c = cols.find((c) => Math.abs(c - a.x) < 90);
    if (c === undefined) cols.push(a.x);
  });
  const row = (x) => cols.findIndex((c) => Math.abs(c - x) < 90);
  return Object.assign({}, L, {
    portrait: true,
    actors: L.actors.map((a) => Object.assign({}, a, { x: 130 + (a.y - 100) * 1.25, y: 140 + row(a.x) * 285 })),
  });
};
const flat = (L) => L.steps.flatMap((s, si) => s.msgs.map((m) => Object.assign({ step: si, dep: s.dep }, m)));
let MSGS = [];

function markRisks(msgs, L) {
  if (L.absent) return;
  for (const m of msgs) {
    const txt = JSON.stringify(m.json || {});
    if (txt.includes("@sha256") && L.id === "create") m.risk = "digest";
    else if (L.id === "resume" && txt.includes("atenet-router")) m.risk = "untrusted";
    else if (L.id === "gateway" && txt.includes("placeholder")) m.risk = "secrets";
    else if (txt.includes("markerLinked") || txt.includes("asDirOwner")) m.risk = "symlink";
    else if (L.id === "locking" && txt.includes("UPDATE locks")) m.risk = "fencing";
    else if (L.id === "ssh" && txt.includes("debug")) m.risk = "debug";
    else if (L.id === "telemetry" && txt.includes("rpc.server.call.duration")) m.risk = "cardinality";
  }
}

function makeRiskBtn(k) {
  const b = el("button", { type: "button", class: "risk", "data-risk": k, "aria-label": "Guardrail: " + RISKS[k].title, "aria-haspopup": "dialog" });
  const svg = svgEl("svg", { viewBox: "0 0 16 16", "aria-hidden": "true" });
  svg.appendChild(svgEl("path", { d: "M8 2.2 14.3 13.3H1.7z" }));
  svg.appendChild(svgEl("path", { d: "M8 6.6v3.1M8 11.6v.1" }));
  b.appendChild(svg);
  return b;
}

function makePlayIcon(playing) {
  const svg = svgEl("svg", { viewBox: "0 0 24 24", "aria-hidden": "true" });
  svg.appendChild(svgEl("path", { d: playing ? "M7 5h3v14H7zM14 5h3v14h-3z" : "M7 4l13 8-13 8z" }));
  return svg;
}

// ── Mode 1 Renderers (zero innerHTML) ──
function renderList() {
  const cur = MSGS[st.idx];
  const container = $("#list");
  const frag = document.createDocumentFragment();
  let last = null;
  for (const l of LESSONS) {
    if (l.group !== last) {
      last = l.group;
      frag.appendChild(el("div", { class: "gh" + (l.group !== "foundations" ? " ns" : "") }, GROUP_HEAD[l.group]));
    }
    const open = l.id === st.lesson.id;
    const since = TM_SINCE[l.id], gone = since && vIdx(st.version) < vIdx(since);
    const ringCls = st.done.has(l.id) ? "done" : st.seen.has(l.id) ? "part" : "";
    const li = el("div", { class: `li ${open ? "open" : ""}${gone ? " gone" : ""}` });
    const titleB = el("b", null, l.code, l.tag ? el("small", null, l.tag) : null);
    const btn = el("button", { type: "button", class: "lh", "data-l": l.id, "aria-expanded": String(open) },
      el("span", { class: "lt" }, titleB, el("em", null, gone ? "Arrives in " + since : l.name)),
      el("span", { class: "ring " + ringCls })
    );
    li.appendChild(btn);
    if (open) {
      const ol = el("ol", { class: "steps" });
      st.lesson.steps.forEach((x, i) => {
        const state = cur && cur.step === i ? "cur" : cur && cur.step > i ? "past" : "";
        const sb = el("button", { type: "button", class: "stp " + state, "data-step": i },
          el("span", { class: "num" }, String(i + 1)),
          el("span", null, el("b", null, x.title, x.dep ? [" ", el("i", { class: "deptag" }, "legacy")] : null))
        );
        ol.appendChild(el("li", null, sb));
      });
      li.appendChild(ol);
    }
    frag.appendChild(li);
  }
  frag.appendChild(el("div", { class: "gh wn" }, "Next Stages & Links"));
  for (const [t, d, u] of WHATS_NEXT) {
    const isHash = u.startsWith("#");
    const a = el("a", { class: "wnl", href: u, target: isHash ? null : "_blank", rel: isHash ? null : "noopener noreferrer" },
      el("b", null, t + (isHash ? " →" : " ↗")),
      el("em", null, d)
    );
    frag.appendChild(a);
  }
  container.replaceChildren(frag);
  if (!$("#left").classList.contains("expanded")) {
    $("#bl-name").textContent = st.lesson.code;
    $("#btn-lessons").setAttribute("aria-label", "Lessons. Current: " + st.lesson.code);
  }
}

function renderOverview() {
  const L = st.lesson;
  $("#ov-title").textContent = L.code;
  $("#ov-name").textContent = L.name;
  const ovSum = $("#ov-sum");
  ovSum.replaceChildren();
  appendFormattedText(ovSum, L.summary);
  $("#ov-ns").hidden = L.group !== "sandbox";

  const deepLinkBox = $("#ov-deep");
  deepLinkBox.replaceChildren();
  if (L.deepDive) {
    const sec = DD.sections.find((s) => s.id === L.deepDive);
    if (sec) {
      deepLinkBox.appendChild(el("a", { class: "ov-deep-btn", href: "#deep-dive/" + sec.id }, "02 Code: " + sec.navTitle + " →"));
    }
  }
  if (L.labStep) {
    const step = LAB.steps.find((s) => s.id === L.labStep);
    if (step) {
      deepLinkBox.appendChild(el("a", { class: "ov-lab-btn", href: "#gke-lab/" + step.id }, "03 " + (L.labLabel || step.navTitle) + " →"));
    }
  }

  const pagerEl = $("#wire-pager");
  if (pagerEl) {
    const li = LESSONS.findIndex((x) => x.id === L.id);
    const prevL = LESSONS[li - 1];
    const nextL = LESSONS[li + 1];
    pagerEl.replaceChildren(
      prevL ? el("button", { type: "button", class: "wp-btn", "data-l": prevL.id }, el("small", null, "← Prev flow"), el("strong", null, prevL.code)) : el("span"),
      nextL
        ? el("button", { type: "button", class: "wp-btn next", "data-l": nextL.id }, el("small", null, "Next flow →"), el("strong", null, nextL.code))
        : el("a", { class: "wp-btn next stage-next", href: "#deep-dive/control-plane" }, el("small", null, "Continue to 02 →"), el("strong", null, "Code Deep Dive"))
    );
  }

  const factsEl = $("#ov-facts");
  factsEl.replaceChildren();
  if (L.facts && L.facts.length) {
    const dl = el("dl", { class: "facts-dl" });
    for (const [k, v] of L.facts) {
      dl.appendChild(el("dt", null, k));
      const dd = el("dd");
      appendFormattedText(dd, v);
      dl.appendChild(dd);
    }
    factsEl.appendChild(el("details", { class: "facts-wrap" },
      el("summary", null, el("span", null, `Key facts & invariants (${L.facts.length})`)),
      dl
    ));
  }

  const moreEl = $("#ov-more");
  moreEl.replaceChildren();
  const ext = (u, t) => el("a", { href: u, target: "_blank", rel: "noopener noreferrer" }, t);
  if (L.links) {
    const lnk = el("span", { class: "lnk" }, L.links.map(([t, u]) => ext(u, t + " ↗")));
    moreEl.appendChild(el("div", { class: "srcs" }, el("span", { class: "lbl" }, "google/ax"), lnk));
  }
  if (st.version !== SPEC) {
    if (L.absent) {
      moreEl.appendChild(el("div", { class: "nextbox tmbox" },
        el("span", { class: "nexttag" }, "Not in " + st.version),
        el("ul", null, el("li", null, `${L.code} arrived in ${L.absent}.`))
      ));
    } else if (L.tmDiff) {
      moreEl.appendChild(el("div", { class: "nextbox tmbox" },
        el("span", { class: "nexttag" }, "In era " + st.version),
        el("ul", null, L.tmDiff.map((x) => el("li", null, x)))
      ));
    }
  }
  if (L.next && st.version === SPEC) {
    moreEl.appendChild(el("div", { class: "nextbox" },
      el("span", { class: "nexttag" }, "Planned Next"),
      el("ul", null, L.next.map((x) => el("li", null, x)))
    ));
  }
  if (L.wip) {
    moreEl.appendChild(el("div", { class: "wipbox" },
      el("span", { class: "wiptag" }, "In-Flight Tracks"),
      el("ul", null, L.wip.map(([t, s, u]) => el("li", null, ext(u, t), " ", el("em", null, s))))
    ));
  }
}

const sizeOf = (m) => {
  const b = new TextEncoder().encode(JSON.stringify(m.json)).length;
  return b > 1024 ? (b / 1024).toFixed(1) + " KB" : b + " B";
};

function renderInspector() {
  const box = $("#insp");
  box.replaceChildren();
  const i = st.selected != null ? st.selected : st.idx;
  const m = MSGS[i];
  if (!m) {
    box.appendChild(el("p", { class: "empty" }, "Press ", el("b", null, "Play"), " or ", el("b", null, "Step"), " (or click any row below) to inspect the wire payload."));
    return;
  }
  const from = actor(m.from) || { label: m.from }, to = actor(m.to) || { label: m.to };
  const method = methodOf(m);
  box.appendChild(el("div", { class: "ih" },
    el("span", { class: "dot k-" + m.kind }),
    el("span", { class: "im" }, method),
    el("span", { class: "isz" }, sizeOf(m))
  ));
  box.appendChild(el("div", { class: "ir" }, `${from.label} → ${to.label} · ${KIND[m.kind] || m.kind} · #${i + 1}`));
  if (m.dep) {
    box.appendChild(el("div", { class: "depbox" }, el("span", { class: "deptag" }, "Historical Era"), el("p", null, m.dep)));
  }
  const pre = el("pre", { class: "json", id: "insp-json" });
  appendJsonHighlighted(pre, m.json);
  box.appendChild(pre);
  if (m.notes) {
    const dl = el("dl", { class: "notes" });
    for (const [k, v] of m.notes) {
      dl.appendChild(el("dt", null, k));
      const dd = el("dd");
      appendFormattedText(dd, v);
      dl.appendChild(dd);
    }
    box.appendChild(dl);
  }
  if (m.risk && RISKS[m.risk]) {
    box.appendChild(el("div", { class: "riskline" },
      makeRiskBtn(m.risk),
      el("p", null, el("b", null, `Guardrail: ${RISKS[m.risk].title}.`), " ", RISKS[m.risk].text, " ", el("a", { href: "#guardrails" }, "See all guardrails →"))
    ));
  }
}

function renderTable() {
  const tbody = $("#tbody");
  const frag = document.createDocumentFragment();
  MSGS.forEach((m, i) => {
    const cls = [i === st.idx ? "cur" : "", i > st.idx ? "fut" : "", i === st.selected ? "sel" : "", m.dep ? "dep" : ""].filter(Boolean).join(" ");
    const method = methodOf(m);
    const fa = actor(m.from) || { label: m.from }, ta = actor(m.to) || { label: m.to };
    const tdMethod = el("td", { class: "mono" }, m.dep ? [el("s", null, method), " ", el("i", { class: "deptag" }, "legacy")] : method);
    const tdInfo = el("td", null, m.info, m.risk ? [" ", makeRiskBtn(m.risk)] : null);
    frag.appendChild(el("tr", { class: cls, "data-i": i, tabindex: "0" },
      el("td", null, el("span", { class: "dot k-" + m.kind }, String(i + 1))),
      el("td", null, fa.label),
      el("td", null, ta.label),
      tdMethod,
      tdInfo
    ));
  });
  tbody.replaceChildren(frag);
  const cur = $("#tbody tr.cur");
  if (cur) {
    const wrap = $("#tablewrap"), head = wrap.querySelector("thead").offsetHeight;
    const top = Math.max(0, cur.offsetTop - head - (wrap.clientHeight - head) / 2 + cur.offsetHeight / 2);
    wrap.scrollTo({ top, behavior: "smooth" });
  }
}

const actor = (id) => st.lesson.actors.find((a) => a.id === id);
function edgePts(a, b) {
  const dx = b.ex - a.ex, dy = b.ey - a.ey;
  const clip = (n, sx, sy) => { const tx = n.hw / Math.abs(sx || 1e-6), ty = n.hh / Math.abs(sy || 1e-6); const k = Math.min(tx, ty); return [n.ex + sx * k, n.ey + sy * k]; };
  const len = Math.hypot(dx, dy) || 1, ux = dx / len, uy = dy / len;
  const off = 5, ox = -uy * off, oy = ux * off;
  const p1 = clip(a, ux, uy), p2 = clip(b, -ux, -uy);
  return [p1[0] + ox, p1[1] + oy, p2[0] + ox, p2[1] + oy];
}

function buildCaption(cap, L, i) {
  const s = L.steps[i] || L.steps[0];
  const rk = (MSGS.find((m) => m.step === i && m.risk) || {}).risk;
  const pw = PLAIN[L.id + "|" + s.title];
  const p = el("p", { class: "plain" });
  appendFormattedText(p, pw || s.desc);
  const items = [
    el("div", { class: "ov" }, `Step ${i + 1} of ${L.steps.length}`, rk ? [" ", makeRiskBtn(rk)] : null, s.dep ? [" ", el("span", { class: "deptag" }, "Historical Era")] : null),
    el("div", { class: "ct" }, s.title),
    p,
  ];
  if (L.absent) items.push(el("button", { type: "button", class: "jump-era", "data-ver": L.absent }, `Switch to ${L.absent} →`));
  if (s.dep) items.push(el("p", { class: "depnote" }, s.dep));
  cap.replaceChildren(...items);
}

let capKey = "";
function fitCaption(L, cap) {
  const w = cap.clientWidth;
  const key = L.id + ":" + (L.vid || "") + ":" + st.version + ":" + w;
  if (!w || key === capKey) return;
  capKey = key;
  cap.style.minHeight = "0";
  let h = 0;
  for (let i = 0; i < L.steps.length; i++) { buildCaption(cap, L, i); h = Math.max(h, cap.offsetHeight); }
  const cur = MSGS[st.idx];
  buildCaption(cap, L, cur ? cur.step : 0);
  cap.style.minHeight = Math.max(70, Math.ceil(h)) + "px";
}

function renderNetwork() {
  const svg = $("#net");
  svg.replaceChildren();
  const L = st.lesson, cur = MSGS[st.idx];
  const defs = svgEl("defs");
  defs.appendChild(parseSvgGroup(`<pattern id="dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" class="gdot"/></pattern><marker id="ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ahp"/></marker>`));
  svg.appendChild(defs);
  svg.appendChild(svgEl("rect", { x: -400, y: -100, width: 1800, height: 800, fill: "url(#dots)" }));
  L.actors.forEach(layoutActor);
  if (L.portrait) L.actors.forEach((a) => Object.assign(a, { ey: (a.by0 + a.by1) / 2, hw: (a.bx1 - a.bx0) / 2 + 8, hh: (a.by1 - a.by0) / 2 + 8 }));

  const zg = svgEl("g", { class: "zones" });
  const zBoxes = [];
  for (const z of L.zones || []) {
    const ms = z.ids.map(actor).filter(Boolean);
    if (!ms.length) continue;
    let x0 = Math.min(...ms.map((m) => m.bx0)) - 16, x1 = Math.max(...ms.map((m) => m.bx1)) + 16;
    const need = 36 + z.label.length * 8.1 + (z.sub ? z.sub.length * 6.9 + 14 : 0);
    if (x1 - x0 < need) { const c = (x0 + x1) / 2; x0 = c - need / 2; x1 = c + need / 2; }
    if (!L.portrait) {
      if (x0 < 10) { x1 += 10 - x0; x0 = 10; }
      if (x1 > 990) { x0 -= x1 - 990; x1 = 990; }
    }
    let y0 = Math.min(...ms.map((m) => m.by0)) - 34, y1 = Math.max(...ms.map((m) => m.by1)) + 10;
    if (!L.portrait) { y0 = Math.max(8, y0); y1 = Math.min(552, y1); }
    zBoxes.push({ x0, y0, x1, y1 });
    const g = svgEl("g", { class: "zone z-" + z.kind });
    g.appendChild(svgEl("rect", { x: x0, y: y0, width: x1 - x0, height: y1 - y0, rx: 16, class: "zb" }));
    const zl = svgEl("text", { x: x0 + 16, y: y0 + 22, class: "zl" });
    zl.textContent = z.label.toUpperCase();
    g.appendChild(zl);
    if (z.sub) {
      const zs = svgEl("text", { x: x0 + 24 + z.label.length * 8.1, y: y0 + 22, class: "zsub" });
      zs.textContent = z.sub;
      g.appendChild(zs);
    }
    zg.appendChild(g);
  }
  svg.appendChild(zg);

  const pairs = new Map();
  MSGS.forEach((m, i) => {
    const k = [m.from, m.to].sort().join("|");
    if (!pairs.has(k)) pairs.set(k, { a: m.from, b: m.to, used: false, host: m.kind === "host" });
    if (i <= st.idx) pairs.get(k).used = true;
    if (m.kind !== "host") pairs.get(k).host = false;
  });
  const eg = svgEl("g");
  for (const [, p] of pairs) {
    const a = actor(p.a), b = actor(p.b);
    if (!a || !b) continue;
    const active = cur && [cur.from, cur.to].sort().join("|") === [p.a, p.b].sort().join("|");
    const [x1, y1, x2, y2] = L.portrait ? (() => { const q = edgePts(a, b); const r = edgePts(b, a); return [(q[0] + r[2]) / 2, (q[1] + r[3]) / 2, (q[2] + r[0]) / 2, (q[3] + r[1]) / 2]; })() : [a.ex, a.ey, b.ex, b.ey];
    eg.appendChild(svgEl("line", { x1, y1, x2, y2, class: "edge" + (active ? " on" : p.used ? " used" : "") + (p.host ? " hostedge" : "") }));
  }
  svg.appendChild(eg);

  const wires = L.wires || {};
  for (const k in wires) {
    const [i, j] = k.split("|"), a = actor(i), b = actor(j);
    if (!a || !b) continue;
    const w = textW(wires[k], 12.5, true) + 18;
    let mx = (a.ex + b.ex) / 2, my = (a.ey + b.ey) / 2;
    for (const frac of [0.5, 0.36, 0.64, 0.28, 0.72, 0.22, 0.78]) {
      const cx = a.ex + (b.ex - a.ex) * frac, cy = a.ey + (b.ey - a.ey) * frac;
      const wx0 = cx - w / 2, wx1 = cx + w / 2, wy0 = cy - 11, wy1 = cy + 11;
      const hitZ = zBoxes.some((z) => Math.min(wx1, z.x1) - Math.max(wx0, z.x0) > 4 && Math.min(wy1, z.y0 + 30) - Math.max(wy0, z.y0) > 2);
      const hitA = L.actors.some((act) => Math.min(wx1, act.bx1) - Math.max(wx0, act.bx0) > 4 && Math.min(wy1, act.by1) - Math.max(wy0, act._ly - 16) > 2);
      if (!hitZ && !hitA) { mx = cx; my = cy; break; }
    }
    const t = svgEl("g", { class: "wire", transform: `translate(${mx},${my})` });
    t.appendChild(svgEl("rect", { x: -w / 2, y: -11, width: w, height: 22, rx: 11 }));
    const wt = svgEl("text", { y: 4, "text-anchor": "middle" });
    wt.textContent = wires[k];
    t.appendChild(wt);
    svg.appendChild(t);
  }

  for (const a of L.actors) {
    const on = cur && (cur.from === a.id || cur.to === a.id);
    const n = svgEl("g", { class: "node iso" + (on ? " on" : ""), "data-actor": a.id });
    const mdl = svgEl("g", { class: "mdl", transform: `translate(${a.x},${a._gy}) scale(${a._k})` });
    mdl.appendChild(parseSvgGroup(a._m));
    n.appendChild(mdl);
    const nl = svgEl("text", { x: a.x, y: a._ly, "text-anchor": "middle", class: "nl halo" });
    nl.textContent = a.label;
    n.appendChild(nl);
    const ns = svgEl("text", { x: a.x, y: a._sy, "text-anchor": "middle", class: "ns halo" });
    ns.textContent = a.sub;
    n.appendChild(ns);
    svg.appendChild(n);
  }

  if (L.portrait) {
    let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
    svg.querySelectorAll(".zones, .node").forEach((node) => { const b = node.getBBox(); if (!b.width) return; x0 = Math.min(x0, b.x); y0 = Math.min(y0, b.y); x1 = Math.max(x1, b.x + b.width); y1 = Math.max(y1, b.y + b.height); });
    const minW = 640; if (x1 - x0 < minW) { const c = (x0 + x1) / 2; x0 = c - minW / 2; x1 = c + minW / 2; }
    if (x1 > x0) { const pad = 18; svg.setAttribute("viewBox", `${x0 - pad} ${y0 - pad} ${x1 - x0 + 2 * pad} ${y1 - y0 + 2 * pad}`); svg.style.aspectRatio = `${x1 - x0 + 2 * pad} / ${y1 - y0 + 2 * pad}`; }
  } else if (svg.getAttribute("viewBox") !== "0 0 1000 560") {
    svg.setAttribute("viewBox", "0 0 1000 560");
    svg.style.aspectRatio = "";
  }

  const cap = $("#caption");
  fitCaption(L, cap);
  buildCaption(cap, L, cur ? cur.step : 0);
  cap.hidden = false;
}

let anim = null;
function animatePacket(m) {
  const svg = $("#net");
  if (anim) { cancelAnimationFrame(anim.raf); anim.g.remove(); anim.trail.remove(); anim = null; }
  const a = actor(m.from), b = actor(m.to);
  if (!a || !b) return;
  const [x1, y1, x2, y2] = edgePts(a, b);
  const label = methodOf(m);
  const g = svgEl("g", { class: "pkt k-" + m.kind + (m.dep ? " dep" : "") });
  const w = Math.max(64, label.length * 7.8 + 32);
  g.appendChild(svgEl("rect", { x: -w / 2, y: -14, width: w, height: 28, rx: 14, class: "pb" }));
  g.appendChild(svgEl("circle", { cx: -w / 2 + 14, cy: 0, r: 4.5, class: "pd" }));
  const pt = svgEl("text", { x: -w / 2 + 25, y: 4.5, class: "pt" });
  pt.textContent = label;
  g.appendChild(pt);
  if (m.dep) {
    const dp = svgEl("text", { x: 0, y: -21, "text-anchor": "middle", class: "pdep" });
    dp.textContent = "LEGACY";
    g.appendChild(dp);
  }
  svg.appendChild(g);
  const trail = svgEl("line", { x1, y1, x2: x1, y2: y1, class: "trail k-" + m.kind, "marker-end": "url(#ah)" });
  svg.insertBefore(trail, g);
  const dur = 850 / st.speed, t0 = performance.now();
  const ease = (t) => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2);
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const tick = (now) => {
    const t = reduce ? 1 : Math.min(1, (now - t0) / dur), e = ease(t);
    const x = x1 + (x2 - x1) * e, y = y1 + (y2 - y1) * e;
    g.setAttribute("transform", `translate(${x},${y})`);
    trail.setAttribute("x2", x); trail.setAttribute("y2", y);
    if (t < 1) anim.raf = requestAnimationFrame(tick);
    else g.classList.add("arrived");
  };
  anim = { g, trail, raf: requestAnimationFrame(tick) };
}

function renderSequence() {
  const svg = $("#seq");
  svg.replaceChildren();
  const L = st.lesson, n = L.actors.length;
  const colW = 1000 / n, top = 92, rowH = 38;
  const zoneOf = (id) => (L.zones || []).find((z) => z.ids.includes(id));
  const H = Math.max(520, top + MSGS.length * rowH + 34);
  svg.setAttribute("viewBox", `0 0 1000 ${H}`);
  svg.style.height = H + "px";
  const defs = svgEl("defs");
  defs.appendChild(parseSvgGroup(`<marker id="sah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" class="ahp"/></marker>`));
  svg.appendChild(defs);
  const cx = {};
  L.actors.forEach((a, i) => {
    const x = colW * i + colW / 2; cx[a.id] = x;
    const z = zoneOf(a.id);
    svg.appendChild(svgEl("line", { x1: x, y1: top - 14, x2: x, y2: H - 10, class: "life" }));
    const hg = svgEl("g", { transform: `translate(${x - 72},14)` });
    hg.appendChild(svgEl("rect", { width: 144, height: 38, rx: 6, class: "nb" }));
    const t1 = svgEl("text", { x: 72, y: 24, "text-anchor": "middle", class: "nl" });
    t1.textContent = a.label;
    hg.appendChild(t1);
    if (z) {
      const t2 = svgEl("text", { x: 72, y: 56, "text-anchor": "middle", class: "zl sz-" + z.kind });
      t2.textContent = z.label.toUpperCase();
      hg.appendChild(t2);
    }
    svg.appendChild(hg);
  });
  let lastStep = -1;
  MSGS.forEach((m, i) => {
    const y = top + 14 + i * rowH, x1 = cx[m.from], x2 = cx[m.to];
    if (x1 == null || x2 == null) return;
    if (m.step !== lastStep) {
      const stTxt = svgEl("text", { x: 8, y: y + 4, class: "sstep" });
      stTxt.textContent = String(m.step + 1);
      svg.appendChild(stTxt);
      lastStep = m.step;
    }
    const vis = i <= st.idx, cur = i === st.idx;
    const label = m.info || methodOf(m);
    const dir = x2 > x1 ? 1 : -1;
    const mg = svgEl("g", { class: `sm k-${m.kind} ${vis ? "" : "fut"} ${cur ? "cur" : ""} ${m.dep ? "dep" : ""}`, "data-i": i });
    mg.appendChild(svgEl("line", { x1: x1 + dir * 4, y1: y, x2: x2 - dir * 4, y2: y, "marker-end": "url(#sah)" }));
    const mt = svgEl("text", { x: (x1 + x2) / 2, y: y - 7, "text-anchor": "middle" });
    if (m.dep) {
      const ts = svgEl("tspan", { class: "sdep" });
      ts.textContent = "LEGACY ";
      mt.appendChild(ts);
    }
    mt.appendChild(document.createTextNode(label.length > 46 ? label.slice(0, 45) + "…" : label));
    mg.appendChild(mt);
    svg.appendChild(mg);
  });
  const curEl = svg.querySelector(".sm.cur");
  if (curEl) {
    const wrap = $("#seqwrap"), y = top + st.idx * rowH;
    if (y > wrap.scrollTop + wrap.clientHeight - 60 || y < wrap.scrollTop) wrap.scrollTo({ top: Math.max(0, y - 120), behavior: "smooth" });
  }
}

function renderTimeline() {
  $("#bv-name").textContent = "Era " + st.version;
  $("#tm-cur").textContent = st.version + (st.version === SPEC ? " · main" : "");
  const line = $("#tm-line");
  line.replaceChildren(...VERSIONS.map(([v, short]) =>
    el("button", { type: "button", "data-ver": v, "aria-pressed": String(v === st.version), title: "AX " + v }, el("i"), el("span", null, short))
  ));
}

function renderVariants() {
  const box = $("#variants"), vs = st.lesson.variants || [];
  box.hidden = !vs.length;
  box.replaceChildren(...vs.map((v) =>
    el("button", { type: "button", "data-variant": v.id, "aria-pressed": String(v.id === st.lesson.vid), title: v.hint || v.label }, v.label)
  ));
}

function renderAll(animate) {
  $(".stage").classList.toggle("absent", !!st.lesson.absent);
  document.body.classList.toggle("focus", appState.mode === "wire" && st.playing && !document.body.classList.contains("intro") && !isNarrow());
  renderTimeline(); renderVariants(); renderList(); renderOverview(); renderInspector(); renderTable();
  $("#viewnet").hidden = st.view !== "network"; $("#seqwrap").hidden = st.view !== "sequence";
  document.querySelectorAll("[data-view]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.view === st.view)));
  if (st.view === "network") { renderNetwork(); if (animate && MSGS[st.idx]) animatePacket(MSGS[st.idx]); }
  else renderSequence();
  const atEnd = st.idx >= MSGS.length - 1, li = LESSONS.findIndex((l) => l.id === st.lesson.id), nxt = LESSONS[(li + 1) % LESSONS.length];
  $("#btn-prev").disabled = st.idx <= 0;
  $("#btn-step").disabled = atEnd;
  $("#btn-speed").textContent = st.speed + "x";
  $("#flowcount").textContent = `${MSGS.length} messages · ${st.lesson.steps.length} steps`;
  $("#mb-play").replaceChildren(makePlayIcon(st.playing));
  $("#mb-play").setAttribute("aria-label", st.playing ? "Pause" : atEnd ? "Replay" : "Play");
  $("#mb-prev").disabled = st.idx <= 0; $("#mb-next").disabled = atEnd;
  $("#mb-count").textContent = `${Math.max(0, st.idx + 1)}/${MSGS.length}`;
  $("#mb-lname").textContent = nxt.code;
  $("#mb-lesson").setAttribute("aria-label", "Next lesson: " + nxt.code);
  $("#btn-play").replaceChildren(makePlayIcon(st.playing), document.createTextNode(st.playing ? "Pause" : (atEnd && st.idx >= 0 ? "Replay" : "Play")));
}

// ── Mode 2 (Code Deep Dive) & Mode 3 (GKE Lab) Renderers ──
function renderBlocks(blocks, headings, idPrefix) {
  const frag = document.createDocumentFragment();
  for (const b of blocks) {
    if (b.type === "text") {
      if (b.heading) {
        const hid = idPrefix ? `${idPrefix}-h-${headings.length}` : null;
        if (headings && hid) headings.push({ id: hid, text: b.heading.replace(/`/g, "") });
        const h3 = el("h3", { class: "art-h3", id: hid });
        appendFormattedText(h3, b.heading);
        frag.appendChild(h3);
      }
      const p = el("p", { class: "art-p" });
      appendFormattedText(p, b.body);
      frag.appendChild(p);
    } else if (b.type === "callout") {
      const titleEl = el("div", { class: "callout-title" });
      appendFormattedText(titleEl, b.title);
      const body = el("div", { class: "callout-body" });
      appendFormattedText(body, b.body);
      frag.appendChild(el("div", { class: "callout tone-" + (b.tone || "info") },
        titleEl,
        body
      ));
    } else if (b.type === "code") {
      const copyBtn = el("button", { type: "button", class: "copy-btn", "data-copy-code": "1" }, "Copy");
      copyBtn._rawCode = b.code;
      const actions = el("div", { class: "code-actions" },
        b.url ? el("a", { class: "code-src", href: b.url, target: "_blank", rel: "noopener noreferrer" }, "GitHub ↗") : null,
        copyBtn
      );
      const pre = el("pre", { class: "code-pre", tabindex: "0" });
      highlightCodeTo(pre, b.code, b.lang);
      frag.appendChild(el("div", { class: "code-card" },
        el("div", { class: "code-head" },
          el("div", { class: "code-meta" },
            el("span", { class: "lang-pill" }, b.lang || "text"),
            el("span", { class: "code-title" }, b.title),
            b.file ? el("span", { class: "code-file" }, b.file) : null
          ),
          actions
        ),
        pre
      ));
    } else if (b.type === "table") {
      const thead = el("thead", null, el("tr", null, b.headers.map((h) => el("th", null, h))));
      const tbody = el("tbody", null, b.rows.map((r) => el("tr", null, r.map((cell) => {
        const td = el("td");
        appendFormattedText(td, cell);
        return td;
      }))));
      let capEl = null;
      if (b.title) {
        capEl = el("div", { class: "art-table-cap" });
        appendFormattedText(capEl, b.title);
      }
      frag.appendChild(el("div", { class: "art-table-wrap", tabindex: "0" },
        capEl,
        el("table", { class: "art-table" }, thead, tbody)
      ));
    } else if (b.type === "svg") {
      const body = el("div", { class: "svg-card-body" }, parseFullSvg(b.svg));
      frag.appendChild(el("div", { class: "svg-card" },
        el("div", { class: "svg-card-head" }, b.title),
        body,
        b.caption ? el("div", { class: "svg-card-cap" }, b.caption) : null
      ));
    }
  }
  return frag;
}

function renderTocPills(headings) {
  if (!headings || headings.length < 3) return null;
  return el("nav", { class: "toc-pills", "aria-label": "On this page" },
    el("span", { class: "toc-lbl" }, "On this page"),
    ...headings.map((h) => el("button", { type: "button", class: "toc-pill", "data-scroll-to": h.id }, h.text))
  );
}

function renderDeepDive() {
  const rail = $("#dd-rail");
  rail.replaceChildren(...DD.sections.map((s, idx) =>
    el("button", {
      type: "button",
      class: "rail-item",
      "data-dd": s.id,
      "aria-current": s.id === appState.ddId ? "true" : null,
    },
      el("span", { class: "rail-num" }, String(idx + 1)),
      el("span", { class: "rail-text" }, el("strong", null, s.navTitle)),
      s.badge ? el("span", { class: "rail-badge" }, s.badge) : null
    )
  ));

  const idx = Math.max(0, DD.sections.findIndex((s) => s.id === appState.ddId));
  const sec = DD.sections[idx];
  const prev = DD.sections[idx - 1], next = DD.sections[idx + 1];
  const headings = [];
  const bodyFrag = renderBlocks(sec.blocks, headings, "dd-" + sec.id);

  const titleH2 = el("h2", { class: "art-title" });
  appendFormattedText(titleH2, sec.title);
  const leadP = el("p", { class: "art-lead" });
  appendFormattedText(leadP, sec.lead);
  const art = el("article", { class: "article" },
    el("p", { class: "art-kicker" }, sec.kicker, sec.badge ? el("span", { class: "rail-badge" }, sec.badge) : null),
    titleH2,
    leadP,
    el("div", { class: "art-actions" },
      sec.wireLesson ? el("a", { class: "art-btn primary", href: "#" + sec.wireLesson }, "01 " + (sec.wireLabel || "Open in Wire Studio") + " →") : null,
      sec.labStep ? el("a", { class: "art-btn", href: "#gke-lab/" + sec.labStep }, "03 " + (sec.labLabel || "Try on GKE Lab") + " →") : null,
      el("a", { class: "art-btn", href: DD.repo, target: "_blank", rel: "noopener noreferrer" }, "google/ax @ " + DD.spec + " ↗")
    ),
    renderTocPills(headings),
    bodyFrag,
    el("div", { class: "art-pager" },
      prev ? el("button", { type: "button", class: "pager-btn", "data-dd": prev.id }, el("small", null, "← Previous"), el("strong", null, prev.navTitle)) : null,
      next ? el("button", { type: "button", class: "pager-btn next", "data-dd": next.id }, el("small", null, "Next →"), el("strong", null, next.navTitle)) : el("a", { class: "pager-btn next", href: "#gke-lab/step-0" }, el("small", null, "Continue to 03 →"), el("strong", null, "GKE Lab: Deploy AX on GKE 1.37+"))
    )
  );
  const canvas = $("#dd-canvas");
  canvas.replaceChildren(art);
  canvas.scrollTop = 0;
}

function renderGkeLab() {
  const total = LAB.steps.length;
  const doneCount = LAB.steps.filter((s) => appState.labDone.has(s.id)).length;
  $("#lab-prog-text").textContent = `${doneCount} / ${total} completed`;
  $("#lab-prog-pct").textContent = `${Math.round((doneCount / total) * 100)}%`;
  $("#lab-prog-bar").style.width = `${(doneCount / total) * 100}%`;

  const rail = $("#lab-rail");
  rail.replaceChildren(...LAB.steps.map((s) => {
    const done = appState.labDone.has(s.id);
    return el("button", {
      type: "button",
      class: "rail-item" + (done ? " is-done" : ""),
      "data-lab": s.id,
      "aria-current": s.id === appState.labId ? "true" : null,
    },
      el("span", { class: "rail-num" }, done ? "✓" : s.num),
      el("span", { class: "rail-text" }, el("strong", null, s.navTitle), el("small", null, s.duration)),
      s.badge ? el("span", { class: "rail-badge g" }, s.badge) : null
    );
  }));

  const idx = Math.max(0, LAB.steps.findIndex((s) => s.id === appState.labId));
  const step = LAB.steps[idx];
  const done = appState.labDone.has(step.id);
  const prev = LAB.steps[idx - 1], next = LAB.steps[idx + 1];
  const headings = [];
  const bodyFrag = renderBlocks(step.blocks, headings, "lab-" + step.id);

  const titleH2 = el("h2", { class: "art-title" });
  appendFormattedText(titleH2, step.title);
  const leadP = el("p", { class: "art-lead" });
  appendFormattedText(leadP, step.lead);
  const art = el("article", { class: "article" },
    el("p", { class: "art-kicker g" }, step.kicker + " · " + step.duration, step.badge ? el("span", { class: "rail-badge g" }, step.badge) : null),
    titleH2,
    leadP,
    el("div", { class: "art-actions" },
      el("button", { type: "button", class: "art-btn " + (done ? "done-btn" : "primary"), "data-lab-toggle": step.id }, done ? "✓ Step Completed (click to undo)" : "Mark Step Complete ✓"),
      step.wireLesson ? el("a", { class: "art-btn", href: "#" + step.wireLesson }, "01 " + (step.wireLabel || "Wire Studio") + " →") : null,
      step.deepDive ? el("a", { class: "art-btn", href: "#deep-dive/" + step.deepDive }, "02 " + (step.deepDiveLabel || "Code Deep Dive") + " →") : null
    ),
    renderTocPills(headings),
    bodyFrag,
    el("div", { class: "art-pager" },
      prev ? el("button", { type: "button", class: "pager-btn", "data-lab": prev.id }, el("small", null, "← Step " + prev.num), el("strong", null, prev.navTitle)) : null,
      next ? el("button", { type: "button", class: "pager-btn next", "data-lab": next.id }, el("small", null, "Next: Step " + next.num + " →"), el("strong", null, next.navTitle)) : el("a", { class: "pager-btn next", href: "#deep-dive/control-plane" }, el("small", null, "Review internals →"), el("strong", null, "02 · Code Deep Dive"))
    )
  );
  const canvas = $("#lab-canvas");
  canvas.replaceChildren(art);
  canvas.scrollTop = 0;
}

// ── Mode Switching & Routing ──
function setMode(mode, opts = {}) {
  hideRisk();
  if (mode !== "wire") stop();
  appState.mode = mode;
  document.body.classList.remove("mode-wire", "mode-deep-dive", "mode-gke-lab");
  document.body.classList.add("mode-" + mode);
  document.querySelectorAll("[data-mode]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.mode === mode)));
  if (mode === "deep-dive") {
    document.body.classList.remove("intro", "focus");
    if (opts.id) appState.ddId = DD.sections.some((s) => s.id === opts.id) ? opts.id : DD.sections[0].id;
    renderDeepDive();
  } else if (mode === "gke-lab") {
    document.body.classList.remove("intro", "focus");
    if (opts.id) appState.labId = LAB.steps.some((s) => s.id === opts.id) ? opts.id : LAB.steps[0].id;
    renderGkeLab();
  } else {
    if (!document.body.classList.contains("intro") && st.idx < 0 && MSGS.length > 0) go(0, false);
    else renderAll(false);
  }
  if (!opts.skipHash) writeHash();
}

// ── Risk Popover ──
let riskPinned = null;
function showRisk(btn, pin) {
  const k = btn.dataset.risk, pop = $("#riskpop");
  if (!RISKS[k]) return;
  if (pin && riskPinned === btn) { hideRisk(); return; }
  pop.replaceChildren(
    el("b", null, RISKS[k].title),
    el("p", null, RISKS[k].text),
    el("a", { href: "#guardrails" }, "See all 7 guardrails →")
  );
  pop.hidden = false;
  const r = btn.getBoundingClientRect(), w = Math.min(310, innerWidth - 24);
  pop.style.width = w + "px";
  const left = Math.max(12, Math.min(innerWidth - w - 12, r.left + r.width / 2 - w / 2));
  const below = r.bottom + 8 + pop.offsetHeight < innerHeight - 80;
  pop.style.left = left + "px";
  pop.style.top = (below ? r.bottom + 8 : r.top - pop.offsetHeight - 8) + "px";
  riskPinned = pin ? btn : null;
}
function hideRisk() { $("#riskpop").hidden = true; riskPinned = null; }
document.addEventListener("pointerover", (e) => { const b = e.target.closest && e.target.closest(".risk"); if (b && e.pointerType === "mouse" && !riskPinned) showRisk(b, false); });
document.addEventListener("pointerout", (e) => { const b = e.target.closest && e.target.closest(".risk"); if (b && e.pointerType === "mouse" && !riskPinned && !(e.relatedTarget && e.relatedTarget.closest && e.relatedTarget.closest("#riskpop"))) hideRisk(); });
document.addEventListener("pointerdown", (e) => { if (!e.target.closest("#riskpop, .risk")) hideRisk(); });
window.addEventListener("scroll", () => { if (!$("#riskpop").hidden) hideRisk(); }, true);

// ── Playback Engine ──
function go(i, animate = true) {
  st.idx = Math.max(-1, Math.min(MSGS.length - 1, i));
  st.selected = null;
  if (st.idx >= 0) st.seen.add(st.lesson.id);
  if (st.idx === MSGS.length - 1 && MSGS.length > 0) st.done.add(st.lesson.id);
  renderAll(animate);
}
function stop() { st.playing = false; clearTimeout(st.timer); }
function loop() {
  if (!st.playing || appState.mode !== "wire") return;
  if (st.idx >= MSGS.length - 1) {
    stop(); renderAll(false);
    if (document.body.classList.contains("intro")) {
      st.timer = setTimeout(() => { if (document.body.classList.contains("intro") && appState.mode === "wire") { st.idx = -1; st.playing = true; loop(); } }, 2400);
    }
    return;
  }
  go(st.idx + 1);
  const m = MSGS[st.idx], next = MSGS[st.idx + 1];
  const pause = next && next.step !== m.step ? 2100 : 1250;
  st.timer = setTimeout(loop, pause / st.speed);
}
function play() {
  if (appState.mode !== "wire") return;
  if (st.playing) { stop(); renderAll(false); return; }
  if (st.idx >= MSGS.length - 1) st.idx = -1;
  st.playing = true; loop();
}
function setLesson(id, vid) {
  stop();
  const base = LESSONS.find((l) => l.id === id) || LESSONS[0];
  if (vid) variantOf[base.id] = vid;
  st.lesson = portrait(resolve(base, variantOf[base.id]));
  MSGS = flat(st.lesson); markRisks(MSGS, st.lesson); st.idx = -1; st.selected = null;
  if (anim) { cancelAnimationFrame(anim.raf); anim = null; }
  renderAll(false);
  const open = document.querySelector(".li.open");
  if (open) {
    const list = $("#list"), top = open.offsetTop - list.offsetTop - 8;
    if (top < list.scrollTop || top > list.scrollTop + list.clientHeight - 200) list.scrollTo({ top, behavior: "smooth" });
  }
  $("#seqwrap").scrollTop = 0;
  go(0, false);
}

// Copy text with fallback for non-HTTPS preview hosts (where navigator.clipboard is unavailable).
function copyText(text, btn, idleLabel) {
  const done = () => {
    btn.textContent = "Copied!";
    setTimeout(() => { btn.textContent = idleLabel; }, 1200);
  };
  if (navigator.clipboard && navigator.clipboard.writeText) {
    navigator.clipboard.writeText(text).then(done, () => fallbackCopy(text, done));
  } else {
    fallbackCopy(text, done);
  }
}
function fallbackCopy(text, onDone) {
  const ta = document.createElement("textarea");
  ta.value = text;
  ta.setAttribute("readonly", "");
  ta.style.position = "fixed";
  ta.style.opacity = "0";
  document.body.appendChild(ta);
  ta.select();
  try { if (document.execCommand("copy")) onDone(); } catch {}
  ta.remove();
}

// ── Event Delegation ──
document.addEventListener("click", (e) => {
  const brand = e.target.closest("a.brand-link");
  if (brand) {
    e.preventDefault();
    enterIntro();
    return;
  }
  const t = e.target.closest("button, tr[data-i], .sm, .node[data-actor]");
  if (!t) return;
  if (t.dataset.scrollTo) {
    const target = document.getElementById(t.dataset.scrollTo);
    if (target) target.scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }
  if (t.dataset.mode) {
    if (t.dataset.mode === "wire" && document.body.classList.contains("intro")) {
      exitIntro("overview");
    } else {
      setMode(t.dataset.mode);
    }
    return;
  }
  if (t.dataset.dd) {
    appState.ddId = t.dataset.dd;
    setMode("deep-dive", { id: t.dataset.dd });
    return;
  }
  if (t.dataset.lab) {
    appState.labId = t.dataset.lab;
    setMode("gke-lab", { id: t.dataset.lab });
    return;
  }
  if (t.dataset.labToggle) {
    const id = t.dataset.labToggle;
    if (appState.labDone.has(id)) appState.labDone.delete(id);
    else appState.labDone.add(id);
    saveLabDone();
    renderGkeLab();
    return;
  }
  if (t.dataset.copyCode && t._rawCode != null) {
    copyText(t._rawCode, t, "Copy");
    return;
  }
  if (t.dataset.risk) { e.stopPropagation(); showRisk(t, true); return; }
  if (t.dataset.actor) {
    const aid = t.dataset.actor;
    const hit = MSGS.findIndex((m, idx) => idx >= st.idx && (m.from === aid || m.to === aid));
    const targetIdx = hit >= 0 ? hit : MSGS.findIndex((m) => m.from === aid || m.to === aid);
    if (targetIdx >= 0) { stop(); go(targetIdx); }
    return;
  }
  if (t.dataset.l) {
    document.body.classList.remove("intro");
    const L = $("#left");
    if (L.classList.contains("expanded")) { L.classList.remove("expanded"); $("#btn-lessons").setAttribute("aria-expanded", "false"); }
    setLesson(t.dataset.l);
    writeHash();
    if (isNarrow()) $("#center").scrollIntoView({ behavior: "smooth", block: "start" });
    return;
  }
  if (t.dataset.ver) {
    $("#left").classList.remove("ver-open");
    $("#btn-ver").setAttribute("aria-expanded", "false");
    st.version = t.dataset.ver;
    setLesson(st.lesson.id, st.lesson.vid);
    writeHash();
    return;
  }
  if (t.dataset.variant) { setLesson(st.lesson.id, t.dataset.variant); writeHash(); return; }
  if (t.dataset.step != null) { stop(); const i = MSGS.findIndex((m) => m.step === +t.dataset.step); if (i >= 0) go(i); return; }
  if (t.dataset.view) { st.view = t.dataset.view; renderAll(false); return; }
  if (t.dataset.i != null) {
    stop();
    const i = +t.dataset.i;
    if (i <= st.idx) { st.selected = i; renderAll(false); renderInspector(); } else go(i);
    return;
  }
  switch (t.id) {
    case "btn-play": case "mb-play": play(); break;
    case "intro-start": exitIntro("overview"); break;
    case "btn-intro": enterIntro(); break;
    case "mb-prev": case "btn-prev": stop(); go(st.idx - 1, false); break;
    case "mb-next": case "btn-step": stop(); go(st.idx + 1); break;
    case "mb-log": { const on = document.body.classList.toggle("log-open"); t.setAttribute("aria-expanded", String(on)); if (on) renderTable(); break; }
    case "mb-lesson": { const li = LESSONS.findIndex((l) => l.id === st.lesson.id); const nxt = LESSONS[(li + 1) % LESSONS.length]; setLesson(nxt.id); writeHash(); window.scrollTo({ top: $("#center").offsetTop - 8, behavior: "smooth" }); break; }
    case "btn-lessons": { const on = $("#left").classList.toggle("expanded"); $("#left").classList.remove("ver-open"); $("#btn-ver").setAttribute("aria-expanded", "false"); t.setAttribute("aria-expanded", String(on)); $("#bl-name").textContent = on ? "Close" : st.lesson.code; break; }
    case "btn-ver": { const on = $("#left").classList.toggle("ver-open"); t.setAttribute("aria-expanded", String(on)); if ($("#left").classList.contains("expanded")) { $("#left").classList.remove("expanded"); $("#btn-lessons").setAttribute("aria-expanded", "false"); $("#bl-name").textContent = st.lesson.code; } break; }
    case "btn-reset": stop(); go(0, false); break;
    case "btn-speed": st.speed = st.speed === 1 ? 2 : st.speed === 2 ? 0.5 : 1; renderAll(false); break;
    case "btn-copy": {
      const i = st.selected != null ? st.selected : st.idx;
      const m = MSGS[i];
      if (m) copyText(JSON.stringify(m.json, null, 2), t, "Copy JSON");
      break;
    }
    case "btn-light": document.documentElement.dataset.theme = "light"; syncTheme(); break;
    case "btn-dark": document.documentElement.dataset.theme = "dark"; syncTheme(); break;
  }
});

document.addEventListener("keydown", (e) => {
  if (e.target.closest("input, textarea")) return;
  if (e.key === "Escape" && !$("#riskpop").hidden) { hideRisk(); return; }
  if (e.key === "Escape" && document.body.classList.contains("log-open")) { document.body.classList.remove("log-open"); $("#mb-log").setAttribute("aria-expanded", "false"); return; }
  if (appState.mode !== "wire") return;
  if (e.key === " ") { e.preventDefault(); play(); }
  else if (e.key === "ArrowRight") { stop(); go(st.idx + 1); }
  else if (e.key === "ArrowLeft") { stop(); go(st.idx - 1, false); }
  else if (e.key === "Enter" && e.target.matches("tr[data-i]")) e.target.click();
});

function syncTheme() {
  const d = document.documentElement.dataset.theme === "dark";
  $("#btn-light").setAttribute("aria-pressed", String(!d));
  $("#btn-dark").setAttribute("aria-pressed", String(d));
}

const refitCaption = () => { capKey = ""; const c = $("#caption"); if (c && st.lesson && appState.mode === "wire") fitCaption(st.lesson, c); };
window.addEventListener("resize", refitCaption);
matchMedia("(max-width:640px)").addEventListener("change", () => { if (appState.mode === "wire") { const i = st.idx; setLesson(st.lesson.id, st.lesson.vid); if (i >= 0) go(i, false); } });
if (document.fonts) { document.fonts.ready.then(refitCaption); document.fonts.addEventListener("loadingdone", refitCaption); }

// ── Unified Hash Router ──
function writeHash() {
  if (appState.mode === "deep-dive") {
    history.replaceState(null, "", "#deep-dive/" + appState.ddId);
  } else if (appState.mode === "gke-lab") {
    history.replaceState(null, "", "#gke-lab/" + appState.labId);
  } else if (document.body.classList.contains("intro")) {
    history.replaceState(null, "", location.pathname + location.search);
  } else {
    const vPart = st.lesson.vid && st.lesson.variants && st.lesson.vid !== st.lesson.variants[0].id ? ":" + st.lesson.vid : "";
    const verPart = st.version !== SPEC ? "@" + st.version : "";
    history.replaceState(null, "", "#" + st.lesson.id + vPart + verPart);
  }
}

function applyHash(raw) {
  const h = (raw || "").replace(/^#/, "");
  if (h.startsWith("deep-dive") || h.startsWith("deepdive")) {
    const rawId = h.split("/")[1] || DD.sections[0].id;
    const id = rawId === "telemetry" ? "telemetry-observability" : rawId;
    setMode("deep-dive", { id, skipHash: true });
    return;
  }
  if (h.startsWith("gke-lab") || h === "gke" || h.startsWith("gke/")) {
    const rawId = h.split("/")[1] || LAB.steps[0].id;
    const alias = { prereqs: "step-0", substrate: "step-2", install: "step-3", examples: "step-4", observability: "step-5", cleanup: "step-6" };
    const id = alias[rawId] || rawId;
    setMode("gke-lab", { id, skipHash: true });
    return;
  }
  const [a, ver] = h.split("@");
  const [id, v] = a.split(":");
  st.version = (ver && VERSIONS.some(([x]) => x === ver)) ? ver : SPEC;
  if (id && LESSONS.some((l) => l.id === id)) {
    document.body.classList.remove("intro");
    setMode("wire", { skipHash: true });
    setLesson(id, v);
  } else {
    setMode("wire", { skipHash: true });
    enterIntro();
  }
}

window.addEventListener("hashchange", () => {
  hideRisk();
  applyHash(location.hash);
});

const headerPicker = matchMedia("(min-width:1241px)");
function placeTimeline() {
  const tm = $("#tm");
  if (!headerPicker.matches) { if (tm.parentElement.id !== "left") $(".ph").after(tm); }
  else if (tm.parentElement.id !== "hver") $("#hver").appendChild(tm);
}
placeTimeline();
headerPicker.addEventListener("change", placeTimeline);

function enterIntro() {
  stop();
  st.version = SPEC;
  st.view = "network";
  document.body.classList.add("intro");
  setMode("wire", { skipHash: true });
  setLesson("overview");
  history.replaceState(null, "", location.pathname + location.search);
  st.idx = -1;
  st.playing = true;
  st.timer = setTimeout(loop, 650);
}
function exitIntro(id) {
  document.body.classList.remove("intro");
  setMode("wire", { skipHash: true });
  setLesson(id || "overview");
  writeHash();
}

// ── Boot ──
syncTheme();
applyHash(location.hash);
})();
"""
