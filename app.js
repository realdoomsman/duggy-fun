// ---- edit these when the coin is live ----
const CONFIG = {
  ca: "9arrRUs5uktFsVBfjjaryXv7QjnP5BmtEdj6evXecsXA", // $DUGGY mint address. empty = "still diggin. soon." and everything that needs it stays off
  pair: { name: "Gold xStock", ticker: "GLDx", mint: "Xsv9hRk1z5ystj9MhnA7Lq4vjSsLwzL2nxrwmwtD3re" }, // gold token the pool trades against
  links: { buy: "https://pump.fun/coin/9arrRUs5uktFsVBfjjaryXv7QjnP5BmtEdj6evXecsXA", chart: "https://dexscreener.com/solana/9arrRUs5uktFsVBfjjaryXv7QjnP5BmtEdj6evXecsXA", x: "https://x.com/duggyfun", telegram: "", stickers: "https://t.me/addstickers/duggyfun", article: "https://x.com/i/article/2126734735057760256" }, // full https:// urls. empty = button stays off
};

// ---------------------------------------------------------------------------------------------
document.documentElement.classList.add("js");
const DATA = Object.assign({ brand: {}, memes: [], comics: [], threads: [], stickers: [], gifs: [], videos: [], reels: [], article: "" }, window.DUGGY || {});
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const REDUCED = matchMedia("(prefers-reduced-motion: reduce)").matches;
const pick = (a) => a[Math.floor(Math.random() * a.length)];
const rnd = (a, b) => a + Math.random() * (b - a);
const FONT = '"Comic Sans MS", "Comic Sans", "Comic Neue", "Chalkboard SE", cursive';
const DIRTS = ["#58341a", "#784e2c", "#9a6a3e", "#3a2210", "#b5835a"];

function el(tag, attrs = {}, kids = []) {
  const n = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v == null || v === false) continue;
    if (k === "text") n.textContent = v;
    else if (k === "class") n.className = v;
    else if (k.startsWith("on")) n.addEventListener(k.slice(2), v);
    else n.setAttribute(k, v === true ? "" : v);
  }
  for (const c of [].concat(kids)) if (c) n.append(c);
  return n;
}

const store = {
  get(k) { try { return localStorage.getItem("duggy." + k); } catch { return null; } },
  set(k, v) { try { localStorage.setItem("duggy." + k, String(v)); } catch { /* private mode: just won't persist */ } },
};

let toastT;
function toast(msg) {
  const t = $("#toast");
  t.textContent = msg;
  t.classList.add("show");
  clearTimeout(toastT);
  toastT = setTimeout(() => t.classList.remove("show"), 1800);
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const ta = el("textarea", { readonly: true, style: "position:fixed;left:-9999px;top:0" });
    ta.value = text;
    document.body.append(ta);
    ta.select();
    let ok = false;
    try { ok = document.execCommand("copy"); } catch { ok = false; }
    ta.remove();
    return ok;
  }
}

// 1-bit text like the ms paint text tool: draw on a scratch canvas, keep only pixels >= 50% alpha.
function bitText(w, h, lines, size, fill, outline, align = "center") {
  const out = el("canvas", { width: w, height: h });
  const octx = out.getContext("2d");
  const img = octx.createImageData(w, h);
  const s = el("canvas", { width: w, height: h }).getContext("2d", { willReadFrequently: true });
  const hex = (c) => [1, 3, 5].map((i) => parseInt(c.slice(i, i + 2), 16));
  const pass = (color, stroke) => {
    s.clearRect(0, 0, w, h);
    s.font = `700 ${size}px ${FONT}`;
    s.textAlign = align;
    s.textBaseline = "top";
    s.lineJoin = "round";
    s.lineWidth = Math.max(4, size / 6);
    s.fillStyle = s.strokeStyle = "#000";
    for (const l of lines) (stroke ? s.strokeText : s.fillText).call(s, l.t, l.x, l.y);
    const a = s.getImageData(0, 0, w, h).data;
    const [r, g, b] = hex(color);
    for (let i = 3; i < a.length; i += 4) {
      if (a[i] >= 128) { img.data[i - 3] = r; img.data[i - 2] = g; img.data[i - 1] = b; img.data[i] = 255; }
    }
  };
  if (outline) pass(outline, true);
  pass(fill, false);
  octx.putImageData(img, 0, 0);
  return out;
}

// =============================================================================================
// sound: off by default, synthesized (no files), only after the visitor turns it on
const SND = (() => {
  let on = store.get("sound") === "1", ac = null, last = 0;
  const btn = $("#snd");
  const paint = () => {
    btn.setAttribute("aria-pressed", on);
    btn.title = on ? "sound (on)" : "sound (off)";
    const i = btn.querySelector("img");
    i.src = on ? "img/ic-sound-on.png" : "img/ic-sound-off.png";
    i.alt = on ? "sound on" : "sound off";
  };
  const ctx = () => {
    if (!ac) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return null; ac = new A(); }
    if (ac.state === "suspended") ac.resume();
    return ac;
  };
  function tone(f0, f1, dur, type = "square", vol = 0.06, delay = 0) {
    const a = ctx(); if (!a) return;
    const t = a.currentTime + delay, o = a.createOscillator(), g = a.createGain();
    o.type = type;
    o.frequency.setValueAtTime(f0, t);
    o.frequency.exponentialRampToValueAtTime(f1, t + dur);
    g.gain.setValueAtTime(vol, t);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(a.destination);
    o.start(t);
    o.stop(t + dur + 0.02);
  }
  function scratch() {
    const a = ctx(); if (!a) return;
    const n = Math.floor(a.sampleRate * 0.06), b = a.createBuffer(1, n, a.sampleRate), d = b.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
    const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain();
    s.buffer = b; f.type = "lowpass"; f.frequency.value = 900 + Math.random() * 500; g.gain.value = 0.18;
    s.connect(f).connect(g).connect(a.destination);
    s.start();
  }
  btn.addEventListener("click", () => {
    on = !on;
    store.set("sound", on ? "1" : "0");
    paint();
    if (on) tone(660, 990, 0.12, "square", 0.05);
  });
  paint();
  return {
    dig() { const t = performance.now(); if (on && t - last > 90) { last = t; scratch(); } },
    ding() { if (on) { tone(1320, 1300, 0.25, "triangle", 0.12); tone(1980, 1960, 0.35, "triangle", 0.08, 0.08); } },
    pop() { if (on) tone(260, 880, 0.12, "square", 0.05); },
  };
})();

// dirt crumbs that fly off a dig (absolute inside `host`, coords in host px)
function crumbs(host, x, y, n = 3, color) {
  if (REDUCED) return;
  for (let i = 0; i < n; i++) {
    const s = Math.round(rnd(4, 9));
    const c = el("i", { class: "crumb" });
    c.style.cssText = `left:${x - s / 2}px;top:${y - s / 2}px;width:${s}px;height:${s}px;background:${color || pick(DIRTS)}`;
    host.append(c);
    const dx = rnd(-70, 70), up = rnd(30, 80);
    c.animate([
      { transform: "translate(0,0)" },
      { transform: `translate(${dx * 0.5}px,${-up}px)`, offset: 0.4 },
      { transform: `translate(${dx}px,${rnd(20, 70)}px)`, opacity: 0 },
    ], { duration: rnd(450, 700), easing: "steps(7)" }).onfinish = () => c.remove();
  }
}

// =============================================================================================
// CA, links, pair
function applyConfig() {
  const ca = (CONFIG.ca || "").trim();
  const caText = $("#ca-text");
  caText.textContent = ca || "still diggin. soon.";
  caText.classList.toggle("empty", !ca);
  $("#ca-copy").disabled = !ca;
  $("#ca-note").textContent = ca
    ? "only trust this CA (here and on our x). check it matches before u swap."
    : "no CA yet. any address u see before it shows up here or on our x is not us.";
  $("#pair-ca").textContent = ca || "still diggin. soon.";
  $("#buy-ca-state").textContent = ca ? "it's the one in the box up top." : "no CA yet. still diggin.";

  const p = CONFIG.pair || {};
  $$("[data-pair]").forEach((n) => { n.textContent = p[n.dataset.pair] || "?"; });
  $("#pair-mint").textContent = p.mint || "not confirmed yet";
  $("#pair-copy").disabled = !p.mint;
  $("#pair-state").textContent = p.ticker ? (ca ? `paired with ${p.ticker}` : `planned pair: ${p.ticker}`) : "pair: not confirmed yet";

  $$("[data-link]").forEach((a) => {
    const url = (CONFIG.links || {})[a.dataset.link];
    if (!a.dataset.label) a.dataset.label = a.firstChild.textContent.trim();
    if (url) {
      a.href = url;
      a.target = "_blank";
      a.rel = "noopener";
      a.removeAttribute("aria-disabled");
      a.textContent = a.dataset.label;
    } else {
      a.removeAttribute("href");
      a.setAttribute("aria-disabled", "true");
      a.replaceChildren(a.dataset.label + " ", el("small", { text: "soon" }));
    }
  });

  const art = (CONFIG.links || {}).article;
  $("#article").hidden = !(art && DATA.article);
  if (art && DATA.article) {
    $("#article-img").src = DATA.article;
    $("#article-link").href = art;
  }
}
$$("[data-link]").forEach((a) => a.addEventListener("click", (e) => {
  if (a.getAttribute("aria-disabled") === "true") { e.preventDefault(); toast("soon. still diggin."); }
}));
$("#ca-copy").addEventListener("click", async () => {
  const ca = (CONFIG.ca || "").trim();
  if (!ca) return;
  toast((await copyText(ca)) ? "CA copied. dug in." : "copy no work. select it by hand.");
});
$("#pair-copy").addEventListener("click", async () => {
  const m = (CONFIG.pair || {}).mint;
  if (m) toast((await copyText(m)) ? `${CONFIG.pair.ticker || "pair"} mint copied.` : "copy no work. select it by hand.");
});
applyConfig();

// =============================================================================================
// glossary
const WORDS = [
  ["still diggin", "chart going down. u holding. duggy too."],
  ["dug in", "holding hard. not leaving the hole."],
  ["dig day", "red day. best day to dig."],
  ["paws too dirty", "can't sell. paws too dirty to press the button."],
  ["duggy heard u", "say it to anyone who say \"bottom is in\"."],
  ["gm. dug all night.", "our gm."],
  ["where bottom?", "duggy go look."],
  ["more hole", "u thought u found the bottom. it was more hole."],
  ["dig for gold", "what duggy do while everyone else dig for bottom.", true],
  ["gold?", "duggy found something shiny. (probably more hole.)", true],
];
$("#gloss").append(...WORDS.map(([w, d, g]) => el("li", { class: g ? "goldy" : null }, [el("dfn", { text: w }), el("span", { text: d })])));

// =============================================================================================
// galleries + lightbox
const LB = { list: [], i: 0, kind: "", opener: null };

function openLB(list, i, kind, opener) {
  Object.assign(LB, { list, i, kind, opener });
  $("#lb").hidden = false;
  document.body.style.overflow = "hidden";
  showLB();
  $("#lb-close").focus();
}
function closeLB() {
  if ($("#lb").hidden) return;
  $("#lb").hidden = true;
  $("#lb-media").textContent = "";
  document.body.style.overflow = "";
  if (LB.opener) LB.opener.focus();
}
function showLB() {
  const it = LB.list[LB.i];
  const media = $("#lb-media");
  media.textContent = "";
  media.classList.toggle("chk", LB.kind === "stickers");
  if (LB.kind === "gifs" && it.play) { // light h264 loop instead of the heavy .gif (the gif stays the download)
    const v = el("video", { src: it.play, poster: it.thumb || null, loop: true, muted: true, playsinline: true, autoplay: !REDUCED,
      controls: REDUCED, width: it.w, height: it.h, "aria-label": it.alt || it.title });
    v.muted = true;
    media.append(v);
  } else media.append(el("img", { src: it.src, alt: it.alt || it.title, width: it.w, height: it.h }));
  $("#lb-title").textContent = it.title;
  $("#lb-count").textContent = `${LB.i + 1} / ${LB.list.length}`;
  const dl = $("#lb-dl");
  dl.href = it.src;
  dl.setAttribute("download", it.file);
  dl.textContent = LB.kind === "gifs" ? "save gif" : "save";
  const dl2 = $("#lb-dl2");
  dl2.hidden = !it.mp4;
  if (it.mp4) { dl2.href = it.mp4; dl2.setAttribute("download", it.mp4.split("/").pop()); dl2.textContent = "save mp4"; }
  $("#lb-prev").hidden = $("#lb-next").hidden = LB.list.length < 2;
}
function stepLB(d) {
  LB.i = (LB.i + d + LB.list.length) % LB.list.length;
  showLB();
}
$("#lb-close").addEventListener("click", closeLB);
$("#lb-prev").addEventListener("click", () => stepLB(-1));
$("#lb-next").addEventListener("click", () => stepLB(1));
$("#lb").addEventListener("click", (e) => { if (e.target.id === "lb" || e.target.id === "lb-media") closeLB(); });
document.addEventListener("keydown", (e) => {
  if ($("#lb").hidden) return;
  if (e.key === "Escape") closeLB();
  else if (e.key === "ArrowLeft") stepLB(-1);
  else if (e.key === "ArrowRight") stepLB(1);
  else if (e.key === "Tab") { // keep focus inside the dialog
    const f = $$("#lb button:not([hidden]), #lb a:not([hidden])");
    const first = f[0], last = f[f.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }
});
// phones: swipe sideways = next / previous (a mostly-vertical swipe is ignored)
let lbT = null;
$("#lb-media").addEventListener("touchstart", (e) => { lbT = e.touches.length === 1 ? { x: e.touches[0].clientX, y: e.touches[0].clientY } : null; }, { passive: true });
$("#lb-media").addEventListener("touchend", (e) => {
  if (!lbT) return;
  const dx = e.changedTouches[0].clientX - lbT.x, dy = e.changedTouches[0].clientY - lbT.y;
  lbT = null;
  if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5 && LB.list.length > 1) stepLB(dx < 0 ? 1 : -1);
});

function gallery(kind, grid) {
  const list = DATA[kind] || [];
  list.forEach((it, i) => {
    const img = el("img", { src: it.thumb || it.src, alt: it.alt || it.title, loading: "lazy", decoding: "async", width: it.w || 480, height: it.h || 480 });
    const tile = el("button", { class: "tile", type: "button", "aria-label": `${it.title}: look big` }, [img, el("span", { class: "cap", text: it.title })]);
    tile.addEventListener("click", () => openLB(list, i, kind, tile));
    const cell = el("div", { class: "cell" }, [tile]);
    if (kind === "gifs" && it.play && !REDUCED) { // still frame in the grid; the light loop plays only while u point at it
      let vid = null;
      const play = (e) => {
        if (e && e.pointerType === "touch") return; // phones: a tap opens it big instead
        if (!vid) {
          vid = el("video", { src: it.play, poster: img.src, muted: true, loop: true, playsinline: true, width: it.w, height: it.h, "aria-hidden": "true" });
          vid.muted = true;
          img.after(vid);
        }
        img.hidden = true;
        vid.hidden = false;
        vid.play().catch(() => {});
      };
      const stop = () => { if (vid) { vid.pause(); vid.hidden = true; img.hidden = false; } };
      tile.addEventListener("pointerenter", play);
      tile.addEventListener("focus", () => { if (tile.matches(":focus-visible")) play(); }); // keyboard only, not a tap
      tile.addEventListener("pointerleave", stop);
      tile.addEventListener("blur", stop);
    }
    cell.append(el("a", { class: "btn dl", href: it.src, download: it.file, text: "save", "aria-label": `save ${it.title}` }));
    grid.append(cell);
  });
}

["memes", "comics", "threads", "stickers", "gifs"].forEach((k) => gallery(k, $(`#${k}-grid`)));
if (matchMedia("(hover: none)").matches) $("#gifs .sub").textContent = "for the replies. tap one to play it.";

// tv: trailer + reels
(() => {
  const vids = DATA.videos || [];
  const main = vids.find((v) => !v.vertical);
  // tall trailer cuts + videos/reels/* all go on the phone shelf
  const shelfItems = [...vids.filter((v) => v !== main).map((v) => ({ ...v, title: v.vertical ? `${v.title.replace(/\s*\b(916|vertical)\b/i, "")} (tall)` : v.title })), ...(DATA.reels || [])];
  if (main) {
    $("#trailer").hidden = false;
    const body = $("#video-body");
    const v = el("video", { controls: true, playsinline: true, preload: "none", src: main.src, width: 1080, height: 1080, "aria-label": "duggy trailer" });
    if (main.poster) { // poster only once the player gets close, so it's not part of the first load
      const io = "IntersectionObserver" in window && new IntersectionObserver((es) => {
        if (es.some((e) => e.isIntersecting)) { io.disconnect(); v.poster = main.poster; }
      }, { rootMargin: "600px 0px" });
      if (io) io.observe($("#tv")); else v.poster = main.poster; // the section: the player is clip-path'd until dug open
    }
    v.textContent = "ur browser can't play this. save it below.";
    body.append(v);
    body.after(el("div", { class: "video-bar" }, [
      el("a", { class: "btn gold", href: main.src, download: main.file, text: `save it${main.mb ? ` (${main.mb} mb)` : ""}` }),
    ]));
  }
  if (shelfItems.length) {
    const shelf = $("#reels");
    shelf.hidden = false;
    shelfItems.forEach((r, n) => {
      const frame = el("div", { class: "frame916" });
      const about = r.alt ? el("p", { class: "vh", id: `reel-about-${n}`, text: r.alt }) : null;
      const btn = el("button", { class: "play", type: "button", "aria-label": `play: ${r.title}`, "aria-describedby": about && about.id }, [
        r.poster ? el("img", { src: r.poster, alt: "", loading: "lazy", decoding: "async", width: 1080, height: 1920 }) : null,
        el("span", { text: "play" }),
      ]);
      btn.addEventListener("click", () => { // no autoplay until u press it, then with sound
        $$("#reels video").forEach((v) => v.pause());
        const v = el("video", { controls: true, playsinline: true, src: r.src, poster: r.poster || null, "aria-label": r.title, "aria-describedby": about && about.id });
        btn.replaceWith(v);
        v.focus();
        v.play().catch(() => {});
      });
      frame.append(btn);
      shelf.append(el("div", { class: "reel" }, [
        el("div", { class: "win" }, [frame]),
        el("p", { text: r.title + (r.length ? ` (${r.length}s)` : "") }),
        about,
        el("a", { class: "btn tiny", href: r.src, download: r.file, text: `save mp4${r.mb ? ` (${r.mb} mb)` : ""}` }),
      ]));
    });
  }
  $("#tv-sub").textContent = main && shelfItems.length ? "the trailer, and tall ones for ur phone." : main ? "the trailer." : "tall ones for ur phone.";
  $(".tv").classList.toggle("both", !!(main && shelfItems.length));
  DATA.tv = [...vids, ...(DATA.reels || [])];
})();

// empty folders = no section, no nav link
for (const sec of $$("[data-section]")) {
  const empty = !(DATA[sec.dataset.section] || []).length;
  sec.hidden = empty;
  $$(`[data-needs="${sec.dataset.section}"]`).forEach((a) => (a.hidden = empty));
}

// =============================================================================================
// hero: dig the dirt, find duggy, sometimes gold
(() => {
  const area = $("#dig-area"), cv = $("#dirt"), under = $("#under");
  const ctx = cv.getContext("2d");
  const PX = 2; // css px per dirt pixel (chunky ms paint pixels)
  const R = { paw: 7, shovel: 13, pick: 22 };
  const SAY_GOLD = ["gold?", "shiny. duggy keep.", "duggy find gold. dig more.", "tiny gold. big hole.", "gold! (small)", "gold. back to diggin."];
  const SAY_DIG = ["find hole. dig hole.", "more hole.", "still diggin.", "no bottom here.", "duggy dig for gold.", "dug in."];
  let tool = "shovel", W = 0, H = 0, lastW = 0, nuggets = [], down = null, strokeLen = 0, checkT = 0, sayT = 0, ready = false, crumbT = 0;
  let mask = new Uint8Array(0), dugCount = 0; // own record of dug pixels: no getImageData, so file:// + tainted canvases are fine
  let holes = +store.get("holes") || 0, gold = +store.get("gold") || 0;
  const tile = new Image();
  tile.src = "img/dirt.png";

  const show = () => { $("#holes").textContent = holes; $("#goldn").textContent = gold; };
  show();

  function say(msg) {
    const s = $("#dig-say");
    s.textContent = msg;
    s.classList.add("show");
    clearTimeout(sayT);
    sayT = setTimeout(() => s.classList.remove("show"), 2300);
  }

  function rectIn(node, pad = 0) { // node rect in css px relative to the dig area
    const a = area.getBoundingClientRect(), r = node.getBoundingClientRect();
    return { x: r.left - a.left - pad, y: r.top - a.top - pad, w: r.width + pad * 2, h: r.height + pad * 2 };
  }
  const hit = (a, b) => a.x < b.x + b.w && b.x < a.x + a.w && a.y < b.y + b.h && b.y < a.y + a.h;

  function paintDirt() {
    mask = new Uint8Array(W * H);
    dugCount = 0;
    ctx.globalCompositeOperation = "source-over";
    ctx.clearRect(0, 0, W, H);
    ctx.fillStyle = tile.complete && tile.naturalWidth ? ctx.createPattern(tile, "repeat") : "#784e2c";
    ctx.fillRect(0, 0, W, H);
    // strata: darker bands + wobbly black lines, like the layers meme
    const bands = 4;
    for (let b = 1; b <= bands; b++) {
      const y0 = Math.round((H * b) / (bands + 1));
      ctx.fillStyle = `rgba(40,20,8,${0.09 * b})`;
      ctx.fillRect(0, y0, W, H - y0);
      ctx.fillStyle = "#000";
      let y = y0;
      for (let x = 0; x < W; x += 3) { y = Math.max(y0 - 4, Math.min(y0 + 4, y + Math.round(rnd(-0.8, 0.8)))); ctx.fillRect(x, y, 3, 2); }
    }
    // grass on top
    ctx.fillStyle = "#22b14c";
    ctx.fillRect(0, 0, W, 9);
    ctx.fillStyle = "#000";
    for (let x = 0, y = 9; x < W; x += 3) { y = Math.max(8, Math.min(11, y + Math.round(rnd(-1, 1)))); ctx.fillRect(x, y, 3, 2); }
    // rocks
    for (let k = 0; k < Math.round((W * H) / 9000); k++) {
      const x = Math.random() * W, y = 16 + Math.random() * (H - 20), r = rnd(3, 9);
      ctx.beginPath();
      for (let i = 0; i < 7; i++) { const a = (i / 7) * Math.PI * 2, rr = r * rnd(0.75, 1.25); ctx.lineTo(x + Math.cos(a) * rr * 1.3, y + Math.sin(a) * rr); }
      ctx.closePath();
      ctx.fillStyle = "#8c8c8c"; ctx.fill(); ctx.lineWidth = 1.5; ctx.strokeStyle = "#000"; ctx.stroke();
    }
    // gold specks (a hint)
    ctx.fillStyle = "#fff200";
    for (let k = 0; k < Math.round((W * H) / 2500); k++) ctx.fillRect(Math.floor(Math.random() * W), 14 + Math.floor(Math.random() * (H - 14)), 1, 1);
  }

  // scratched-in sign, put on the biggest patch of dirt that's still there
  function drawSign() {
    const sz = Math.max(11, Math.min(17, Math.round(W / 34)));
    ctx.font = `700 ${sz}px ${FONT}`;
    const tw = ctx.measureText("dig here. find gold.").width + 8, th = sz * 2.6;
    let best = null;
    for (const fx of [0.5, 0.35, 0.65, 0.22, 0.78]) {
      for (let y = H - th - 4; y > H * 0.15; y -= sz) {
        const x = W * fx - tw / 2;
        if (x < 2 || x + tw > W - 2) continue;
        const s = dugShare({ x: x * PX, y: y * PX, w: tw * PX, h: th * PX });
        if (!best || s < best.s - 0.001) best = { s, x: W * fx, y };
        if (s === 0) break;
      }
      if (best && best.s === 0) break;
    }
    if (!best) return;
    ctx.globalCompositeOperation = "source-atop";
    ctx.drawImage(bitText(W, H, [
      { t: "dig here. find gold.", x: best.x, y: best.y },
      { t: matchMedia("(pointer: coarse)").matches ? "(swipe sideways)" : "(drag / swipe)", x: best.x, y: best.y + sz * 1.3 },
    ], sz, "#fff200", "#000000"), 0, 0);
    ctx.globalCompositeOperation = "source-over";
  }

  function disc(x, y, r, fn) {
    for (let dy = -r; dy <= r; dy++) {
      const dx = Math.floor(Math.sqrt(r * r - dy * dy));
      fn(Math.round(x - dx), Math.round(y + dy), dx * 2 + 1);
    }
  }
  function dig(x, y, r) {
    r = Math.max(2, Math.round(r + rnd(-1, 1)));
    ctx.globalCompositeOperation = "source-atop"; // darken the rim only where dirt is left
    ctx.fillStyle = "#3a2210";
    disc(x, y, r + 2, (a, b, w) => ctx.fillRect(a, b, w, 1));
    ctx.globalCompositeOperation = "source-over";
    disc(x, y, r, (a, b, w) => {
      ctx.clearRect(a, b, w, 1);
      if (b < 0 || b >= H) return;
      const x0 = Math.max(0, a), x1 = Math.min(W, a + w), row = b * W;
      for (let i = x0; i < x1; i++) if (!mask[row + i]) { mask[row + i] = 1; dugCount++; }
    });
  }
  function digLine(a, b, r) {
    const d = Math.hypot(b.x - a.x, b.y - a.y), step = Math.max(1, r * 0.45), n = Math.ceil(d / step);
    for (let i = 1; i <= n; i++) dig(a.x + ((b.x - a.x) * i) / n, a.y + ((b.y - a.y) * i) / n, r);
  }

  function dugShare(r) { // share of a css-px rect that's dug out
    const x0 = Math.max(0, Math.floor(r.x / PX)), y0 = Math.max(0, Math.floor(r.y / PX));
    const x1 = Math.min(W, Math.ceil((r.x + r.w) / PX)), y1 = Math.min(H, Math.ceil((r.y + r.h) / PX));
    let dug = 0, all = 0;
    for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) { all++; dug += mask[y * W + x]; }
    return all ? dug / all : 1;
  }

  // nuggets go only where there's still dirt on top, never over the words or duggy's face
  function placeNuggets() {
    nuggets.forEach((n) => n.img.remove());
    nuggets = [];
    const aw = area.clientWidth, ah = area.clientHeight;
    const text = rectIn($("#under-text"), 8), duggy = rectIn($("#under-duggy"), 0);
    const face = { x: duggy.x + duggy.w * 0.22, y: duggy.y, w: duggy.w * 0.56, h: duggy.h * 0.75 };
    const want = aw < 640 ? 4 : 7;
    for (let tries = 0; tries < 800 && nuggets.length < want; tries++) {
      const size = rnd(44, 72);
      const r = { x: rnd(8, aw - size - 8), y: rnd(34, ah - size - 12), w: size, h: size * 0.78 };
      if (hit(r, text) || hit(r, face) || dugShare({ x: r.x - 12, y: r.y - 12, w: r.w + 24, h: r.h + 24 }) > 0.01 ||
        nuggets.some((n) => hit(r, { x: n.r.x - 10, y: n.r.y - 10, w: n.r.w + 20, h: n.r.h + 20 }))) continue;
      const img = el("img", { class: "nug", src: `img/nugget-${1 + (nuggets.length % 3)}.png`, alt: "", width: 99, height: 75 });
      img.style.cssText = `left:${r.x}px;top:${r.y}px;width:${r.w}px;rotate:${Math.round(rnd(-20, 20))}deg`;
      under.append(img);
      nuggets.push({ r, img, found: false });
    }
  }

  function check() {
    checkT = 0;
    for (const n of nuggets) {
      if (n.found) continue;
      if (dugShare(n.r) >= 0.5) {
        n.found = true;
        n.img.classList.add("found");
        gold++;
        store.set("gold", gold);
        show();
        const plus = el("span", { class: "plus", text: "+1 gold" });
        plus.style.cssText = `left:${n.r.x}px;top:${n.r.y - 10}px`;
        area.append(plus);
        setTimeout(() => plus.remove(), 1200);
        crumbs(area, n.r.x + n.r.w / 2, n.r.y + n.r.h / 2, 6, pick(["#ffc90e", "#fff200"]));
        SND.ding();
        say(pick(SAY_GOLD));
        if (nuggets.every((m) => m.found)) setTimeout(() => say("all the gold here found. bucket = more dirt."), 1700);
      }
    }
  }
  const queueCheck = () => { if (!checkT) checkT = setTimeout(check, 80); };

  // the auto-dig: someone already dug out the words and duggy's face, so the hero reads with zero input
  function intro(animate, done) {
    const text = rectIn($("#under-text"), 10), duggy = rectIn($("#under-duggy"), 0);
    const narrow = area.clientWidth < 640;
    const r = R.pick, pts = [];
    const zig = (b) => {
      const x0 = b.x / PX, x1 = (b.x + b.w) / PX, y0 = b.y / PX, y1 = (b.y + b.h) / PX;
      let dir = 1;
      for (let y = y0 + r * 0.5; y <= y1 + r * 0.2; y += r * 1.3) {
        const row = [];
        const a = x0 + rnd(-r, r * 0.6), b = x1 + rnd(-r * 0.6, r); // ragged ends, like it was dug by paw
        for (let x = a; x <= b; x += r * 0.5) row.push({ x, y: y + rnd(-3, 3) });
        pts.push(...(dir > 0 ? row : row.reverse()));
        dir = -dir;
      }
    };
    zig(text);
    zig(narrow ? { x: duggy.x + duggy.w * 0.2, y: duggy.y + duggy.h * 0.06, w: duggy.w * 0.6, h: duggy.h * 0.58 }
      : { x: duggy.x + duggy.w * 0.08, y: duggy.y + duggy.h * 0.02, w: duggy.w * 0.84, h: duggy.h * 0.7 });
    if (!animate) { for (const p of pts) dig(p.x, p.y, r); done(); return; }
    let i = 0;
    const per = Math.max(6, Math.ceil(pts.length / 60));
    const tick = () => {
      for (let k = 0; k < per && i < pts.length; k++, i++) dig(pts[i].x, pts[i].y, r);
      if (i < pts.length) {
        if (i % (per * 3) < per) crumbs(area, pts[i].x * PX, pts[i].y * PX, 2);
        requestAnimationFrame(tick);
      } else done();
    };
    requestAnimationFrame(tick);
  }

  function layout(animate) {
    lastW = area.clientWidth;
    W = Math.ceil(area.clientWidth / PX);
    H = Math.ceil(area.clientHeight / PX);
    cv.width = W;
    cv.height = H;
    ready = false;
    nuggets.forEach((n) => n.img.remove());
    nuggets = [];
    paintDirt();
    intro(animate && !REDUCED, () => { drawSign(); placeNuggets(); ready = true; });
  }

  const pos = (e) => {
    const b = cv.getBoundingClientRect();
    return { x: ((e.clientX - b.left) / b.width) * W, y: ((e.clientY - b.top) / b.height) * H };
  };
  const fling = (p) => {
    const t = performance.now();
    if (t - crumbT > 45) { crumbT = t; crumbs(area, p.x * PX, p.y * PX, 2); }
    SND.dig();
  };
  // touch: wait for a sideways move before digging, so a vertical swipe just scrolls (css touch-action: pan-y)
  let started = false;
  cv.addEventListener("pointerdown", (e) => {
    if (e.button > 0) return;
    cv.setPointerCapture(e.pointerId);
    down = pos(e);
    strokeLen = 0;
    started = e.pointerType !== "touch";
    if (!started) return;
    dig(down.x, down.y, R[tool]);
    fling(down);
    queueCheck();
  });
  cv.addEventListener("pointermove", (e) => {
    if (!down) return;
    const p = pos(e);
    if (!started) {
      const dx = Math.abs(p.x - down.x), dy = Math.abs(p.y - down.y);
      if (dx + dy < 3) return;
      if (dy > dx) { down = null; return; } // that's a scroll, not a dig
      started = true;
    }
    digLine(down, p, R[tool]);
    strokeLen += Math.hypot(p.x - down.x, p.y - down.y);
    down = p;
    fling(p);
    queueCheck();
  });
  const end = (e) => {
    if (!down) return;
    if (!started && e.type === "pointerup") { // a plain tap on a phone digs one hole
      started = true;
      dig(down.x, down.y, R[tool]);
      fling(down);
    }
    down = null;
    if (!started) return;
    check();
    holes++;
    store.set("holes", holes);
    show();
    if (ready && dugCount / (W * H) > 0.95) say("no bottom. more hole. (bucket = more dirt)");
    else if (holes % 6 === 0 && strokeLen > 10) say(pick(SAY_DIG));
  };
  cv.addEventListener("pointerup", end);
  cv.addEventListener("pointercancel", end);
  cv.addEventListener("lostpointercapture", end);

  $$(".tool").forEach((b) => b.addEventListener("click", () => {
    if (b.dataset.tool === "refill") {
      paintDirt();
      drawSign();
      placeNuggets();
      SND.pop();
      say("dirt back. new gold in there somewhere.");
      return;
    }
    tool = b.dataset.tool;
    $$(".tool[data-tool]:not([data-tool=refill])").forEach((t) => { t.classList.toggle("on", t === b); t.setAttribute("aria-pressed", t === b); });
  }));

  // colour box: what colour is under the dirt
  const SW = ["#ffffff", "#000000", "#7f7f7f", "#c3c3c3", "#880015", "#ed1c24", "#ff7f27", "#ffc90e", "#fff200", "#efe4b0", "#22b14c", "#b5e61d",
    "#99d9ea", "#7092be", "#3f48cc", "#c8bfe7", "#a349a4", "#ffaec9", "#f08096", "#b97a57", "#b5835a", "#d6aa7a", "#7a4f2d", "#784e2c",
    "#58341a", "#1c100a", "#fffde0", "#e0e0e0"];
  const setUnder = (c) => {
    document.documentElement.style.setProperty("--under", c);
    $$("#swatches button").forEach((b) => b.classList.toggle("on", b.dataset.c === c));
  };
  $("#swatches").append(...SW.map((c) => el("button", { type: "button", "data-c": c, style: `background:${c}`, title: c, "aria-label": `colour under the dirt ${c}`, onclick: () => setUnder(c) })));
  setUnder("#ffffff");

  // start once fonts + images are in (so the dug-out patch lines up with the words), never later than ~1.5s
  const imgs = [tile, ...$$("#under img")];
  const loaded = Promise.all(imgs.map((i) => (i.complete ? 0 : new Promise((r) => { i.addEventListener("load", r); i.addEventListener("error", r); }))));
  const fonts = document.fonts ? document.fonts.ready : Promise.resolve();
  Promise.race([Promise.all([loaded, fonts]), new Promise((r) => setTimeout(r, 1500))]).then(() => {
    layout(true);
    let rt;
    new ResizeObserver(() => {
      if (Math.abs(area.clientWidth - lastW) < 30) return;
      clearTimeout(rt);
      rt = setTimeout(() => layout(false), 200);
    }).observe(area);
  });
})();

// line boil: flip every painted 2-frame drawing at once (~4 fps, like the gifs)
if (!REDUCED) setInterval(() => document.documentElement.classList.toggle("boil-b"), 240);

// =============================================================================================
// scroll stuff: blocks get dug open, duggy pops out of his holes
(() => {
  const blocks = $$(".dig-in");
  const done = (n) => { n.classList.remove("digging"); n.classList.add("dug"); };
  if (REDUCED || !("IntersectionObserver" in window)) { blocks.forEach(done); $$(".pop").forEach((p) => p.classList.add("up")); return; }
  // observe the parent: chrome counts a fully clip-path'd element as not intersecting
  const owner = new Map();
  const io = new IntersectionObserver((ents) => {
    for (const e of ents) {
      if (!e.isIntersecting) continue;
      io.unobserve(e.target);
      const n = owner.get(e.target);
      n.classList.add("digging");
      const fin = (ev) => { if (ev.target === n) { n.removeEventListener("animationend", fin); done(n); } };
      n.addEventListener("animationend", fin);
      setTimeout(() => done(n), 1400); // in case animationend never fires
    }
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0 });
  blocks.forEach((b) => { owner.set(b.parentElement, b); io.observe(b.parentElement); });
  // safety net: never leave a block buried if the observer misbehaves
  let sweepT = 0;
  const sweep = () => {
    sweepT = 0;
    blocks.forEach((b) => { if (!b.classList.contains("dug") && !b.classList.contains("digging") && b.parentElement.getBoundingClientRect().top < innerHeight * 0.6) done(b); });
  };
  addEventListener("scroll", () => { if (!sweepT) sweepT = setTimeout(sweep, 1500); }, { passive: true });
  const pio = new IntersectionObserver((ents) => {
    for (const e of ents) {
      e.target.classList.toggle("up", e.isIntersecting);
      if (e.isIntersecting) SND.pop();
    }
  }, { threshold: 0.6 });
  $$(".pop").forEach((p) => pio.observe(p));
})();

// click (almost) anywhere = little hole + dirt
(() => {
  if (REDUCED) return;
  const layer = $("#holes-layer");
  const skip = "a, button, input, textarea, select, label, canvas, video, summary, .tile, .lb, .win .title, [role=button], fieldset";
  layer.style.position = "absolute";
  document.addEventListener("pointerdown", (e) => {
    if (e.button !== 0 || e.target.closest(skip) || !$("#lb").hidden) return;
    const x = e.pageX, y = e.pageY;
    const h = el("img", { src: `img/hole-${1 + Math.floor(Math.random() * 3)}.png`, alt: "" });
    h.style.cssText = `left:${x}px;top:${y}px`;
    layer.append(h);
    crumbs(layer, x, y, 4);
    SND.dig();
    const all = layer.querySelectorAll("img");
    if (all.length > 10) all[0].remove();
    setTimeout(() => { h.classList.add("out"); setTimeout(() => h.remove(), 520); }, 3500);
  });
})();

// =============================================================================================
// meme maker
(() => {
  const cv = $("#mk"), ctx = cv.getContext("2d");
  const S = 1000;
  const BGS = ["field", "layers", "mine", "gold", "digday", "white", "red"];
  const COLORS = ["#000000", "#7f7f7f", "#880015", "#ed1c24", "#ff7f27", "#fff200", "#22b14c", "#99d9ea", "#3f48cc", "#a349a4",
    "#b5835a", "#7a4f2d", "#784e2c", "#1c100a", "#ffffff", "#c3c3c3", "#b97a57", "#ffaec9", "#ffc90e", "#efe4b0", "#b5e61d",
    "#7092be", "#c8bfe7", "#d6aa7a", "#f08096", "#58341a", "#fffde0", "#e0e0e0"];
  const CAPS = [["where bottom?", "duggy go look"], ["everyone dig for bottom", "duggy dig for gold"], ["chart: down", "duggy: still diggin"],
    ["they said bottom is in", "duggy heard u"], ["gm", "dug all night"], ["find hole. dig hole.", "find more hole"],
    ["paws too dirty", "to sell"], ["red day?", "dig day"], ["found gold?", "found more hole"], ["dug in", "not leaving"],
    ["one day gold", "today hole"], ["duggy no ask why", "duggy dig"]];
  const sprites = [];
  const addSprite = (src, label, duggy) => sprites.push({ src, label, duggy });
  ["duggy-arms-up", "duggy-stand"].forEach((k) => DATA.brand[k] && addSprite(DATA.brand[k], k.replace("-", " "), true));
  (DATA.stickers || []).forEach((s) => addSprite(s.src, s.title, true));
  [1, 2, 3].forEach((n) => addSprite(`img/nugget-${n}.png`, "gold nugget"));
  addSprite("img/hole-3.png", "hole");
  if (DATA.brand.logo) addSprite(DATA.brand.logo, "logo");

  const cache = new Map();
  const load = (src) => {
    if (!cache.has(src)) cache.set(src, new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = rej; i.src = src; }));
    return cache.get(src);
  };

  const st = { bg: { img: null, color: "#ffffff", key: "field" }, items: [], sel: -1, tc: "#000000", textLayer: null };
  const msg = (t) => { $("#mk-msg").textContent = t; };

  function wrap(text, size) {
    ctx.font = `700 ${size}px ${FONT}`;
    const words = text.trim().split(/\s+/).filter(Boolean), lines = [];
    let cur = "";
    for (const w of words) {
      const t = cur ? cur + " " + w : w;
      if (ctx.measureText(t).width > S - 70 && cur) { lines.push(cur); cur = w; } else cur = t;
    }
    if (cur) lines.push(cur);
    return lines;
  }
  function buildText() {
    const size = +$("#mk-tsize").value, lh = Math.round(size * 1.15);
    const top = wrap($("#mk-top").value, size), bot = wrap($("#mk-bot").value, size);
    const lines = [
      ...top.map((t, i) => ({ t, x: S / 2, y: 24 + i * lh })),
      ...bot.map((t, i) => ({ t, x: S / 2, y: S - 30 - (bot.length - i) * lh })),
    ];
    st.textLayer = lines.length ? bitText(S, S, lines, size, st.tc, st.tc === "#000000" ? null : "#000000") : null;
  }

  const box = (it) => ({ hw: (it.w * it.s) / 2, hh: (it.h * it.s) / 2 });
  function render(sel = true) {
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = st.bg.color;
    ctx.fillRect(0, 0, S, S);
    if (st.bg.img) ctx.drawImage(st.bg.img, 0, 0, S, S);
    st.items.forEach((it) => {
      ctx.save();
      ctx.translate(it.x, it.y);
      ctx.rotate(it.rot);
      ctx.scale(it.s * (it.flip ? -1 : 1), it.s);
      ctx.drawImage(it.img, -it.w / 2, -it.h / 2, it.w, it.h);
      ctx.restore();
    });
    if (st.textLayer) ctx.drawImage(st.textLayer, 0, 0);
    const it = st.items[st.sel];
    if (sel && it) { // ms paint dashed selection + a yellow corner to resize
      const { hw, hh } = box(it);
      ctx.save();
      ctx.translate(it.x, it.y);
      ctx.rotate(it.rot);
      ctx.lineWidth = 3;
      ctx.setLineDash([12, 8]);
      ctx.strokeStyle = "#000";
      ctx.strokeRect(-hw, -hh, hw * 2, hh * 2);
      ctx.setLineDash([]);
      ctx.fillStyle = "#ffc90e";
      ctx.fillRect(hw - 16, hh - 16, 32, 32);
      ctx.strokeRect(hw - 16, hh - 16, 32, 32);
      ctx.restore();
    }
  }

  function syncSliders() {
    const it = st.items[st.sel];
    $("#mk-size").value = it ? it.s : 1;
    $("#mk-rot").value = it ? Math.round((it.rot * 180) / Math.PI) : 0;
    ["#mk-size", "#mk-rot", "#mk-flip", "#mk-front", "#mk-del"].forEach((s) => ($(s).disabled = !it));
  }
  const select = (i) => { st.sel = i; cv.classList.toggle("picked", i >= 0); syncSliders(); render(); };

  async function addItem(src, opts = {}) {
    try {
      const img = await load(src);
      const k = 430 / Math.max(img.naturalWidth, img.naturalHeight);
      st.items.push(Object.assign({ img, src, w: img.naturalWidth * k, h: img.naturalHeight * k, x: S / 2 + rnd(-80, 80),
        y: S / 2 + rnd(-40, 80), s: 1, rot: 0, flip: false }, opts));
      select(st.items.length - 1);
    } catch { msg("that one no load. try another."); }
  }
  async function setBg(key, color) {
    st.bg.key = key;
    if (key) {
      try { st.bg.img = await load(`img/bg-${key}.png`); } catch { st.bg.img = null; }
    } else { st.bg.img = null; st.bg.color = color; }
    $$("#mk-bgs button").forEach((b) => b.classList.toggle("on", b.dataset.bg === key));
    $$("#mk-colors button").forEach((b) => b.classList.toggle("on", !key && b.dataset.c === color));
    render();
  }

  $("#mk-bgs").append(...BGS.map((k) => el("button", { type: "button", "data-bg": k, title: k, "aria-label": `scene: ${k}`, onclick: () => setBg(k) },
    [el("img", { src: `img/bg-${k}-t.png`, alt: "", width: 96, height: 96, loading: "lazy" })])));
  $("#mk-colors").append(...COLORS.map((c) => el("button", { type: "button", "data-c": c, style: `background:${c}`, title: c,
    "aria-label": `flat colour ${c}`, onclick: () => setBg(null, c) })));
  $("#mk-sprites").append(...sprites.map((s) => el("button", { type: "button", title: s.label, "aria-label": `add ${s.label}`, onclick: () => addItem(s.src) },
    [el("img", { src: s.src, alt: "", loading: "lazy" })])));

  const pt = (e) => {
    const b = cv.getBoundingClientRect();
    return { x: ((e.clientX - b.left - cv.clientLeft) / cv.clientWidth) * S, y: ((e.clientY - b.top - cv.clientTop) / cv.clientHeight) * S };
  };
  const local = (it, p) => {
    const dx = p.x - it.x, dy = p.y - it.y, c = Math.cos(-it.rot), s = Math.sin(-it.rot);
    return { x: dx * c - dy * s, y: dx * s + dy * c };
  };
  const hitItem = (p) => {
    for (let i = st.items.length - 1; i >= 0; i--) {
      const it = st.items[i], l = local(it, p), { hw, hh } = box(it);
      if (Math.abs(l.x) <= hw && Math.abs(l.y) <= hh) return i;
    }
    return -1;
  };
  const ptrs = new Map();
  let drag = null;
  cv.addEventListener("pointerdown", (e) => {
    cv.setPointerCapture(e.pointerId);
    const p = pt(e);
    ptrs.set(e.pointerId, p);
    const it = st.items[st.sel];
    if (ptrs.size === 2 && it) {
      const [a, b] = [...ptrs.values()];
      drag = { mode: "pinch", d0: Math.hypot(a.x - b.x, a.y - b.y), s0: it.s };
      return;
    }
    if (it) {
      const l = local(it, p), { hw, hh } = box(it);
      const tol = e.pointerType === "touch" ? Math.max(36, (22 * S) / cv.clientWidth) : 36; // ~22 css px for a finger on a phone-sized canvas
      if (Math.abs(l.x - hw) < tol && Math.abs(l.y - hh) < tol) {
        drag = { mode: "scale", d0: Math.hypot(p.x - it.x, p.y - it.y), s0: it.s };
        return;
      }
    }
    const i = hitItem(p);
    select(i);
    if (i >= 0) { drag = { mode: "move", dx: p.x - st.items[i].x, dy: p.y - st.items[i].y }; cv.classList.add("drag"); }
  });
  cv.addEventListener("pointermove", (e) => {
    if (!ptrs.has(e.pointerId)) return;
    const p = pt(e);
    ptrs.set(e.pointerId, p);
    const it = st.items[st.sel];
    if (!drag || !it) return;
    if (drag.mode === "move") { it.x = p.x - drag.dx; it.y = p.y - drag.dy; }
    else if (drag.mode === "scale") it.s = Math.max(0.1, Math.min(3, (drag.s0 * Math.hypot(p.x - it.x, p.y - it.y)) / Math.max(1, drag.d0)));
    else if (drag.mode === "pinch" && ptrs.size === 2) {
      const [a, b] = [...ptrs.values()];
      it.s = Math.max(0.1, Math.min(3, (drag.s0 * Math.hypot(a.x - b.x, a.y - b.y)) / Math.max(1, drag.d0)));
    }
    $("#mk-size").value = it.s;
    render();
  });
  const up = (e) => { ptrs.delete(e.pointerId); if (!ptrs.size) { drag = null; cv.classList.remove("drag"); } };
  cv.addEventListener("pointerup", up);
  cv.addEventListener("pointercancel", up);
  cv.addEventListener("wheel", (e) => {
    const it = st.items[st.sel];
    if (!it || hitItem(pt(e)) !== st.sel) return;
    e.preventDefault();
    it.s = Math.max(0.1, Math.min(3, it.s * (e.deltaY < 0 ? 1.08 : 1 / 1.08)));
    syncSliders();
    render();
  }, { passive: false });
  cv.tabIndex = 0;
  cv.addEventListener("keydown", (e) => {
    const it = st.items[st.sel];
    if (!it) return;
    const k = { ArrowLeft: [-10, 0], ArrowRight: [10, 0], ArrowUp: [0, -10], ArrowDown: [0, 10] }[e.key];
    if (k) { e.preventDefault(); it.x += k[0]; it.y += k[1]; render(); }
    else if (e.key === "Delete" || e.key === "Backspace") { e.preventDefault(); $("#mk-del").click(); }
  });

  $("#mk-size").addEventListener("input", (e) => { const it = st.items[st.sel]; if (it) { it.s = +e.target.value; render(); } });
  $("#mk-rot").addEventListener("input", (e) => { const it = st.items[st.sel]; if (it) { it.rot = (+e.target.value * Math.PI) / 180; render(); } });
  $("#mk-flip").addEventListener("click", () => { const it = st.items[st.sel]; if (it) { it.flip = !it.flip; render(); } });
  $("#mk-front").addEventListener("click", () => {
    if (st.sel < 0) return;
    st.items.push(...st.items.splice(st.sel, 1));
    select(st.items.length - 1);
  });
  $("#mk-del").addEventListener("click", () => {
    if (st.sel < 0) return;
    st.items.splice(st.sel, 1);
    select(-1);
  });
  ["#mk-top", "#mk-bot", "#mk-tsize"].forEach((s) => $(s).addEventListener("input", () => { buildText(); render(); }));
  const setTc = (c) => {
    st.tc = c;
    $$("[data-tc]").forEach((x) => { x.classList.toggle("on", x.dataset.tc === c); x.setAttribute("aria-pressed", x.dataset.tc === c); });
    buildText();
    render();
  };
  $$("[data-tc]").forEach((b) => b.addEventListener("click", () => setTc(b.dataset.tc)));
  $("#mk-clear").addEventListener("click", () => {
    st.items = [];
    $("#mk-top").value = $("#mk-bot").value = "";
    buildText();
    select(-1);
    setBg("white");
  });
  $("#mk-random").addEventListener("click", async () => {
    const [t, b] = pick(CAPS);
    $("#mk-top").value = t;
    $("#mk-bot").value = b;
    const bg = pick(BGS);
    st.items = [];
    await setBg(bg);
    setTc(["mine", "red"].includes(bg) ? "#ffffff" : "#000000");
    const duggys = sprites.filter((s) => s.duggy);
    if (duggys.length) await addItem(pick(duggys).src, { x: 500, y: 560, s: rnd(0.9, 1.2), flip: Math.random() < 0.5 });
    if (Math.random() < 0.6) await addItem(`img/nugget-${1 + Math.floor(Math.random() * 3)}.png`, { x: rnd(200, 800), y: 770, s: 0.3 });
    select(-1);
  });
  $("#mk-dl").addEventListener("click", () => {
    render(false);
    try {
      cv.toBlob((blob) => {
        render();
        if (!blob) { msg("couldn't make the png. try again."); return; }
        const url = URL.createObjectURL(blob);
        const a = el("a", { href: url, download: `duggy-meme-${Date.now().toString(36)}.png` });
        document.body.append(a);
        a.click();
        a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 4000);
        msg("saved. now post it.");
        SND.pop();
      }, "image/png");
    } catch {
      render();
      msg("ur browser no let pages save opened as a file. open it from a server, or right-click the picture > save image.");
    }
  });

  // first scene loads when the maker gets close, not on page load
  const boot = async () => {
    await setBg("field");
    buildText();
    const first = sprites.find((s) => /arms-up/.test(s.src)) || sprites[0];
    if (first) await addItem(first.src, { x: 500, y: 590, s: 1 });
    await addItem("img/nugget-1.png", { x: 800, y: 800, s: 0.35, rot: 0.2 });
    select(-1);
  };
  if (!("IntersectionObserver" in window)) boot();
  else {
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); boot(); } }, { rootMargin: "800px 0px" });
    io.observe($("#maker")); // not the canvas: it sits in a clip-path'd .dig-in block until that's dug open
  }
})();
