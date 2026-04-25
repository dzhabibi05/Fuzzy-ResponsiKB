// ─── Membership Function Colors ───────────────────────────────────────
const MF_COLORS = {
  nitrogen:   ["#86efac", "#4ade80", "#16a34a"],
  ph:         ["#fca5a5", "#fbbf24", "#60a5fa"],
  kelembaban: ["#fed7aa", "#67e8f9", "#3b82f6"],
  output:     ["#4ade80", "#86efac", "#fbbf24", "#f97316", "#ef4444"],
};

const OUTPUT_LABELS = ["Sangat Rendah", "Rendah", "Sedang", "Tinggi", "Sangat Tinggi"];
const OUTPUT_KEYS   = ["sangat_rendah", "rendah", "sedang", "tinggi", "sangat_tinggi"];

// ─── Slider Init ──────────────────────────────────────────────────────
const sliders = {
  nitrogen:   { el: document.getElementById("nitrogen"),   badge: document.getElementById("nitrogen-val"),   unit: "mg/kg", decimals: 0 },
  ph:         { el: document.getElementById("ph"),         badge: document.getElementById("ph-val"),         unit: "pH",    decimals: 1 },
  kelembaban: { el: document.getElementById("kelembaban"), badge: document.getElementById("kelembaban-val"), unit: "%",     decimals: 0 },
};

Object.entries(sliders).forEach(([key, s]) => {
  const update = () => {
    const val = parseFloat(s.el.value).toFixed(s.decimals);
    s.badge.innerHTML = `${val} <small>${s.unit}</small>`;
    updateSliderFill(s.el);
  };
  s.el.addEventListener("input", update);
  update();
});

function updateSliderFill(el) {
  const pct = ((el.value - el.min) / (el.max - el.min)) * 100;
  el.style.background = `linear-gradient(to right, var(--green) ${pct}%, var(--green-xl) ${pct}%)`;
}

// Init fills
Object.values(sliders).forEach(s => updateSliderFill(s.el));

// ─── Mini MF Bar Initializer ──────────────────────────────────────────
function renderMiniMF(containerId, labels, colors, values = [0, 0, 0]) {
  const el = document.getElementById(containerId);
  el.innerHTML = "";
  labels.forEach((lbl, i) => {
    const wrap  = document.createElement("div");
    wrap.className = "mf-bar-wrap";

    const bar   = document.createElement("div");
    bar.className = "mf-bar";
    const h = Math.max(2, Math.round(values[i] * 32));
    bar.style.cssText = `height:${h}px; background:${colors[i]};`;

    const label = document.createElement("div");
    label.className = "mf-bar-label";
    label.textContent = lbl;

    wrap.appendChild(bar);
    wrap.appendChild(label);
    el.appendChild(wrap);
  });
}

// Initialize empty bars
renderMiniMF("mf-nitrogen",   ["Rendah","Sedang","Tinggi"],       MF_COLORS.nitrogen);
renderMiniMF("mf-ph",         ["Asam","Netral","Basa"],           MF_COLORS.ph);
renderMiniMF("mf-kelembaban", ["Kering","Lembab","Basah"],        MF_COLORS.kelembaban);

function updateMiniMF(containerId, values, colors) {
  const bars = document.querySelectorAll(`#${containerId} .mf-bar`);
  bars.forEach((bar, i) => {
    const h = Math.max(2, Math.round(values[i] * 32));
    bar.style.height = h + "px";
    bar.style.background = colors[i];
  });
}

// ─── Output MF Bars ───────────────────────────────────────────────────
function renderOutputMF(outputMf) {
  const container = document.getElementById("output-mf-bars");
  container.innerHTML = "";

  OUTPUT_KEYS.forEach((key, i) => {
    const val = outputMf[key] || 0;
    const h   = Math.max(2, Math.round(val * 52));

    const wrap = document.createElement("div");
    wrap.className = "out-bar-wrap";

    const valEl = document.createElement("div");
    valEl.className = "out-bar-val";
    valEl.textContent = val.toFixed(2);

    const bar = document.createElement("div");
    bar.className = "out-bar";
    bar.style.cssText = `height:${h}px; background:${MF_COLORS.output[i]};`;

    const lbl = document.createElement("div");
    lbl.className = "out-bar-label";
    lbl.textContent = OUTPUT_LABELS[i].replace(" ", "\u00A0");

    wrap.appendChild(valEl);
    wrap.appendChild(bar);
    wrap.appendChild(lbl);
    container.appendChild(wrap);
  });
}

// ─── Hitung Button ────────────────────────────────────────────────────
const btnHitung      = document.getElementById("btn-hitung");
const resultIdle     = document.getElementById("result-idle");
const resultContent  = document.getElementById("result-content");
const dosisNumber    = document.getElementById("dosis-number");
const dosisBadge     = document.getElementById("dosis-badge");
const gaugeFill      = document.getElementById("gauge-fill");
const saranText      = document.getElementById("saran-text");

btnHitung.addEventListener("click", async () => {
  btnHitung.classList.add("loading");
  btnHitung.querySelector("span").textContent = "Menghitung...";

  const payload = {
    nitrogen:   parseFloat(sliders.nitrogen.el.value),
    ph:         parseFloat(sliders.ph.el.value),
    kelembaban: parseFloat(sliders.kelembaban.el.value),
  };

  try {
    const res  = await fetch("/hitung", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    displayResult(data);
  } catch (e) {
    alert("Gagal menghubungi server. Pastikan Flask berjalan.");
  } finally {
    btnHitung.classList.remove("loading");
    btnHitung.querySelector("span").textContent = "Hitung Dosis Pupuk";
  }
});

function displayResult(data) {
  // Show result panel
  resultIdle.classList.add("hidden");
  resultContent.classList.remove("hidden");

  // Dosis number
  dosisNumber.textContent = data.dosis;
  dosisNumber.style.color = data.warna;

  // Badge
  dosisBadge.textContent = data.kategori;
  dosisBadge.style.cssText = `background:${data.warna}22; color:${data.warna}; border:1px solid ${data.warna}55;`;

  // Gauge
  const pct = Math.min(100, (data.dosis / 300) * 100);
  gaugeFill.style.width = pct + "%";

  // Saran
  saranText.textContent = data.saran;

  // Mini MF bars update
  const mf = data.membership;
  updateMiniMF("mf-nitrogen",
    [mf.nitrogen.rendah, mf.nitrogen.sedang, mf.nitrogen.tinggi],
    MF_COLORS.nitrogen
  );
  updateMiniMF("mf-ph",
    [mf.ph.asam, mf.ph.netral, mf.ph.basa],
    MF_COLORS.ph
  );
  updateMiniMF("mf-kelembaban",
    [mf.kelembaban.kering, mf.kelembaban.lembab, mf.kelembaban.basah],
    MF_COLORS.kelembaban
  );

  // Output MF bars
  renderOutputMF(mf.output);

  // Animate number
  animateNumber(dosisNumber, 0, data.dosis, 600);
}

function animateNumber(el, from, to, duration) {
  const start = performance.now();
  const update = (now) => {
    const t = Math.min((now - start) / duration, 1);
    const ease = 1 - Math.pow(1 - t, 3);
    el.textContent = (from + (to - from) * ease).toFixed(2);
    if (t < 1) requestAnimationFrame(update);
    else el.textContent = to;
  };
  requestAnimationFrame(update);
}
