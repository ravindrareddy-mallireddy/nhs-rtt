(() => {
  const D = window.DATA, N = D.nhs;
  const BLUE = "#005eb8", ORANGE = "#c2540a"; // England blue, chosen trust orange, as on the Tableau dashboard
  const NS = "http://www.w3.org/2000/svg";
  const $ = (s) => document.querySelector(s);
  const fmt = (n) => (n == null ? "n/a" : Math.round(n).toLocaleString("en-GB"));
  const pct = (x, d = 1) => (x == null ? "n/a" : (x * 100).toFixed(d) + "%");
  const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  const monthLabel = (m, long) => { const [y, mo] = m.split("-"); return MON[+mo - 1] + " " + (long ? y : y.slice(2)); };

  function svg(tag, attrs = {}, parent) {
    const e = document.createElementNS(NS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }
  function h(tag, attrs = {}, text) {
    const e = document.createElement(tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (text != null) e.textContent = text;
    return e;
  }

  /* ---------- tooltip ---------- */
  const tip = $("#tip");
  function showTip(ev, title, rows) {
    tip.replaceChildren();
    tip.appendChild(h("div", { class: "t" }, title));
    rows.forEach(([name, val, color]) => {
      const r = h("div", { class: "r" });
      const l = h("span");
      if (color) { const k = h("i"); k.style.borderColor = color; l.appendChild(k); }
      l.appendChild(document.createTextNode(name));
      r.appendChild(l); r.appendChild(h("b", {}, val));
      tip.appendChild(r);
    });
    tip.hidden = false;
    const w = tip.offsetWidth, hh = tip.offsetHeight;
    let x = ev.clientX + 14, y = ev.clientY + 14;
    if (x + w > innerWidth - 8) x = ev.clientX - w - 14;
    if (y + hh > innerHeight - 8) y = ev.clientY - hh - 14;
    tip.style.left = Math.max(8, x) + "px"; tip.style.top = Math.max(8, y) + "px";
  }
  const hideTip = () => { tip.hidden = true; };
  function attachTip(node, fn) {
    node.addEventListener("pointermove", (e) => fn(e));
    node.addEventListener("pointerleave", hideTip);
    node.addEventListener("focus", () => { const r = node.getBoundingClientRect(); fn({ clientX: r.left + r.width / 2, clientY: r.top }); });
    node.addEventListener("blur", hideTip);
  }

  const last = N.months.length - 1;
  const hasN = !!$("#nhs-tiles");

  /* ---------- trust picker and measure ---------- */
  const engShare = (key) => N.months.map((_, i) => N.england[key][i] / N.england.tot[i]);
  const S = { code: N.home, metric: "o52" };
  const names = {};
  const dl = $("#trust-list") || h("datalist");
  Object.entries(N.trusts).forEach(([c, t]) => {
    names[t.name.toLowerCase()] = c;
    const o = h("option"); o.value = t.name; dl.appendChild(o);
  });
  const tin = $("#trust-input") || h("input");
  const msg = (text) => { const e = $("#trust-msg"); if (e) { e.textContent = text; e.hidden = !text; } };
  if (hasN) tin.value = N.trusts[S.code].name;
  tin.addEventListener("focus", () => tin.select());
  tin.addEventListener("input", () => {
    const c = names[tin.value.trim().toLowerCase()];
    if (c) msg("");
    if (c && c !== S.code) { S.code = c; renderNhs(); }
  });
  // say why nothing changed when the search has no October 2026 data
  tin.addEventListener("change", () => {
    const q = tin.value.trim().toLowerCase();
    if (!q || names[q]) return msg("");
    const hits = q.length < 4 ? [] : N.nodata.filter(([n]) => n.toLowerCase().includes(q));
    msg(hits.length === 1
      ? "No " + monthLabel(N.months[last], true) + " data for " + hits[0][0] + " (last month in this data: " + monthLabel(hits[0][1], true) + "). Still showing " + N.trusts[S.code].name + "."
      : "No trust matches that name. Pick one from the list. Still showing " + N.trusts[S.code].name + ".");
  });
  tin.addEventListener("blur", () => { tin.value = N.trusts[S.code].name; });
  document.querySelectorAll('input[name="metric"]').forEach((r) => r.addEventListener("change", () => { S.metric = r.value; renderNhs(); }));

  const METRIC = {
    o52: { title: "Share of waiting list over 52 weeks", fmt: (v) => pct(v, 2), share: true },
    w18: { title: "Share waiting within 18 weeks", fmt: (v) => pct(v, 1), share: true },
    tot: { title: "Pathways on the waiting list", fmt: fmt, share: false },
  };

  function renderNhs() {
    const t = N.trusts[S.code], m = METRIC[S.metric];
    const tr = t.tot[last], o = t.o52[last], w = t.w18[last];
    const eo = N.england.o52[last] / N.england.tot[last], ew = N.england.w18[last] / N.england.tot[last];
    const gap = o / tr - eo;
    const tr0 = t.tot[last - 12], o0 = t.o52[last - 12];
    const way = (a, b) => (b > a ? "up" : "down");
    $("#answer").textContent = tr0 == null ? "" : (() => {
      const ch = tr / tr0 - 1;
      const list = ch === 0 ? "the list is unchanged" : "the list is " + way(tr0, tr) + " " + pct(Math.abs(ch)) + " on a year";
      const long = o === o0 ? "waits over 52 weeks are unchanged at " + fmt(o) : "waits over 52 weeks are " + way(o0, o) + " from " + fmt(o0) + " to " + fmt(o);
      const but = ch !== 0 && o !== o0 && (ch < 0) === (o > o0) ? ", but " : " and ";
      return t.name.replace(/,? (Hospitals )?NHS.*$/, "") + ", " + monthLabel(N.months[last], true) + ": " + list + but + long + ".";
    })();
    const tiles = $("#nhs-tiles"); tiles.replaceChildren();
    [
      ["Waiting list, " + monthLabel(N.months[last], true), fmt(tr), "12 months earlier: " + fmt(tr0)],
      ["Over 52 weeks", pct(o / tr, 2), fmt(o) + " pathways (12 months earlier: " + fmt(o0) + "); England " + pct(eo, 2)],
      ["Waiting within 18 weeks", pct(w / tr), "England " + pct(ew) + " (standard: 92%)"],
      ["Gap to England, over 52 weeks", (gap >= 0 ? "+" : "") + (gap * 100).toFixed(2) + " pts", gap > 0 ? "Worse than England" : gap < 0 ? "Better than England" : "Same as England"],
    ].forEach(([k, v, d]) => {
      const x = h("div", { class: "tile" });
      x.appendChild(h("div", { class: "k" }, k)); x.appendChild(h("div", { class: "v" }, v)); x.appendChild(h("div", { class: "d" }, d));
      tiles.appendChild(x);
    });

    const series = [];
    const own = t[S.metric];
    series.push({ name: t.name, color: ORANGE, vals: m.share ? own.map((v, i) => (v == null ? null : v / t.tot[i])) : own });
    if (m.share) series.push({ name: "England", color: BLUE, vals: engShare(S.metric) });
    $("#line-title").textContent = m.title;
    $("#line-sub").textContent = m.share ? t.name + " compared with England (England is a share of submitted data)" : t.name + ": England is left out because its count is not comparable (see note below)";
    const lg = $("#line-legend"); lg.replaceChildren();
    series.forEach((s) => { const sp = h("span"); const k = h("i", { class: "key" }); k.style.borderColor = s.color; sp.appendChild(k); sp.appendChild(document.createTextNode(s.name)); lg.appendChild(sp); });
    lineChart($("#line-chart"), series, m.fmt, !m.share);
    lineTable(series, m.fmt);
    specBars(t);
  }

  function nice(max) {
    const p = Math.pow(10, Math.floor(Math.log10(max))), f = max / p;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 4 ? 4 : f <= 8 ? 8 : 10) * p;
  }

  function lineChart(host, series, f, counts) {
    host.replaceChildren();
    const W = Math.max(320, host.clientWidth), H = 300, L = 54, R = 14, T = 12, B = 30;
    const all = series.flatMap((s) => s.vals.filter((v) => v != null));
    const lo = 0, hi = Math.max(...all); // every chart starts at zero
    const top = nice(hi * 1.08);
    const x = (i) => L + (i * (W - L - R)) / (N.months.length - 1);
    const y = (v) => T + (1 - (v - lo) / (top - lo)) * (H - T - B);
    const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "presentation" }, host);
    const g = svg("g", { class: "grid" }, s), ax = svg("g", { class: "axis" }, s);
    for (let k = 0; k <= 4; k++) {
      const v = lo + ((top - lo) * k) / 4;
      svg("line", { x1: L, x2: W - R, y1: y(v), y2: y(v) }, g);
      const lab = svg("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end" }, ax);
      lab.textContent = counts ? (v >= 1000 ? Math.round(v / 1000) + "k" : v) : (v * 100).toFixed(v * 100 < 10 ? 1 : 0) + "%";
    }
    N.months.forEach((m, i) => {
      const step = W < 560 ? 6 : 3; // fewer month labels on narrow screens so they do not overlap
      if ((last - i) % step !== 0) return;
      const t = svg("text", { x: x(i), y: H - 8, "text-anchor": "middle" }, ax);
      t.textContent = monthLabel(m);
    });
    series.forEach((se) => {
      let d = "", pen = false;
      se.vals.forEach((v, i) => { if (v == null) { pen = false; return; } d += (pen ? "L" : "M") + x(i).toFixed(1) + " " + y(v).toFixed(1); pen = true; });
      svg("path", { d, fill: "none", stroke: se.color, "stroke-width": 2, "stroke-linejoin": "round", "stroke-linecap": "round" }, s);
      const li = se.vals.length - 1;
      if (se.vals[li] != null) svg("circle", { cx: x(li), cy: y(se.vals[li]), r: 4.5, fill: se.color, stroke: "#fff", "stroke-width": 2 }, s);
    });
    const cross = svg("line", { y1: T, y2: H - B, stroke: "#8798a8", "stroke-width": 1, visibility: "hidden" }, s);
    const dots = series.map((se) => svg("circle", { r: 5, fill: se.color, stroke: "#fff", "stroke-width": 2, visibility: "hidden" }, s));
    const hit = svg("rect", { x: L, y: T, width: W - L - R, height: H - T - B, fill: "transparent", tabindex: 0, role: "img", "aria-label": "Chart values by month. Use left and right arrow keys." }, s);
    let cur = last;
    const at = (i, ev) => {
      cur = i;
      cross.setAttribute("x1", x(i)); cross.setAttribute("x2", x(i)); cross.setAttribute("visibility", "visible");
      series.forEach((se, k) => { const v = se.vals[i]; if (v == null) dots[k].setAttribute("visibility", "hidden"); else { dots[k].setAttribute("cx", x(i)); dots[k].setAttribute("cy", y(v)); dots[k].setAttribute("visibility", "visible"); } });
      showTip(ev, monthLabel(N.months[i], true), series.map((se) => [se.name, f(se.vals[i]), se.color]));
    };
    const idx = (ev) => { const r = s.getBoundingClientRect(); const px = ((ev.clientX - r.left) / r.width) * W; return Math.max(0, Math.min(N.months.length - 1, Math.round(((px - L) / (W - L - R)) * (N.months.length - 1)))); };
    hit.addEventListener("pointermove", (ev) => at(idx(ev), ev));
    const off = () => { hideTip(); cross.setAttribute("visibility", "hidden"); dots.forEach((d) => d.setAttribute("visibility", "hidden")); };
    hit.addEventListener("pointerleave", off); hit.addEventListener("blur", off);
    hit.addEventListener("keydown", (ev) => {
      if (ev.key !== "ArrowLeft" && ev.key !== "ArrowRight") return;
      ev.preventDefault();
      const i = Math.max(0, Math.min(N.months.length - 1, cur + (ev.key === "ArrowRight" ? 1 : -1)));
      const r = s.getBoundingClientRect(); at(i, { clientX: r.left + (x(i) / W) * r.width, clientY: r.top + 40 });
    });
  }

  function lineTable(series, f) {
    const box = $("#line-table"); box.replaceChildren();
    const sc = h("div", { class: "scroll" }), tb = h("table"), hd = h("thead"), tr = h("tr");
    tr.appendChild(h("th", {}, "Month")); series.forEach((s) => tr.appendChild(h("th", {}, s.name)));
    hd.appendChild(tr); tb.appendChild(hd);
    const bd = h("tbody");
    N.months.forEach((m, i) => { const r = h("tr"); r.appendChild(h("td", {}, monthLabel(m, true))); series.forEach((s) => r.appendChild(h("td", {}, f(s.vals[i])))); bd.appendChild(r); });
    tb.appendChild(bd); sc.appendChild(tb); box.appendChild(sc);
  }

  function hbar(host, rows, max, opts = {}) {
    // rows: {name, value, label, tip:[title, rows], mark}
    host.replaceChildren();
    rows.forEach((r) => {
      const row = h("div", { class: "hrow", tabindex: 0 });
      const n = h("span", { class: "n", title: r.name }, r.name);
      const bar = h("span", { class: "bar" });
      const b = h("b"); b.style.width = Math.max(0.5, (r.value / max) * 100) + "%"; if (r.color) b.style.background = r.color;
      bar.appendChild(b);
      if (r.mark != null) { const u = h("u"); u.style.left = (r.mark / max) * 100 + "%"; bar.appendChild(u); }
      row.append(n, bar, h("span", { class: "v" }, r.label));
      attachTip(row, (ev) => showTip(ev, r.tip[0], r.tip[1]));
      host.appendChild(row);
    });
  }

  function specBars(t) {
    const rows = t.spec.filter((s) => s[2] > 0).slice(0, 8);
    $("#spec-sub").textContent = "Waits over 52 weeks at " + t.name.replace(/ NHS.*$/, "") + " (up to 8 specialties), " + monthLabel(N.months[last], true);
    const max = Math.max(1, ...rows.map((r) => r[2]));
    hbar($("#spec-chart"), rows.map((r) => ({
      name: r[0], value: r[2], label: fmt(r[2]),
      tip: [r[0], [["Waiting over 52 weeks", fmt(r[2])], ["On the list", fmt(r[1])], ["Share over 52 weeks", pct(r[1] ? r[2] / r[1] : 0, 1)]]],
    })), max);
    if (!rows.length) $("#spec-chart").appendChild(h("p", { class: "psub" }, "No waits over 52 weeks."));
  }

  /* ---------- screenshots lightbox ---------- */
  const lb = $("#lightbox") || h("dialog"), lbi = lb.querySelector("img") || h("img");
  document.querySelectorAll(".shot").forEach((b) => b.addEventListener("click", () => { lbi.src = b.dataset.src; lbi.alt = b.dataset.alt; lb.showModal(); }));
  lb.addEventListener("click", (ev) => { if (ev.target === lb || ev.target.classList.contains("close")) lb.close(); });

  /* ---------- go ---------- */
  const all = () => { renderNhs(); };
  all();
  let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(all, 150); });
})();
