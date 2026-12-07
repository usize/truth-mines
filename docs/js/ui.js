/* The Truth Mines: the page. Everything it computes comes from core.js; this file only draws and listens. */
(function () {
  "use strict";
  var TM = window.TM, G = TM.G;
  var $ = function (id) { return document.getElementById(id); };
  var css = function (name) { return getComputedStyle(document.documentElement).getPropertyValue(name).trim(); };
  var fmt = function (n) { return n.toLocaleString("en-US"); };
  var reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var el = function (tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html !== undefined) e.innerHTML = html; return e; };

  /* ---------- the two voices ---------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll("[data-setview]"));
  function setView(v, record) {
    document.documentElement.setAttribute("data-view", v);
    tabs.forEach(function (b) { b.setAttribute("aria-selected", String(b.getAttribute("data-setview") === v)); });
    if (record) { try { localStorage.setItem("tm-view", v); } catch (e) { /* private window: fine */ } }
    window.dispatchEvent(new Event("resize"));
  }
  tabs.forEach(function (b) { b.addEventListener("click", function () { setView(b.getAttribute("data-setview"), true); }); });
  (function () {
    var v = "plain";
    try { v = localStorage.getItem("tm-view") || v; } catch (e) { /* ignore */ }
    if (location.hash === "#advanced") v = "adv";
    if (location.hash === "#plain") v = "plain";
    setView(v === "adv" ? "adv" : "plain", false);
  })();

  /* ---------- links into the repository, when the page is served from <owner>.github.io/<repo>/ ---------- */
  (function () {
    var host = location.hostname, parts = location.pathname.split("/").filter(Boolean);
    if (!/\.github\.io$/.test(host) || !parts.length) return;
    var base = "https://github.com/" + host.split(".")[0] + "/" + parts[0];
    Array.prototype.forEach.call(document.querySelectorAll("[data-repo-path]"), function (s) {
      var p = s.getAttribute("data-repo-path"), a = document.createElement("a");
      a.href = base + (p ? (/\.[a-z]+$/.test(p) ? "/blob/main/" : "/tree/main/") + p : "");
      a.textContent = s.textContent; s.textContent = ""; s.appendChild(a);
    });
  })();

  /* ---------- the graph, built once ---------- */
  var g624 = TM.build624();
  function layersFrom(s) { var d = TM.bfs(g624.adj, s).dist, h = []; for (var i = 0; i < d.length; i++) h[d[i]] = (h[d[i]] || 0) + 1; return h; }

  function bars(box, ceil, actual, labels) {
    box.innerHTML = "";
    var max = Math.max.apply(null, ceil), lg = function (x) { return Math.log(x + 1) / Math.log(max + 1); };
    ceil.forEach(function (c, i) {
      var col = el("div", "col"), bar = el("div", "bar"), fill = el("div", "fill");
      bar.style.height = Math.max(3, 100 * lg(c)) + "%";
      fill.style.height = (actual ? 100 * Math.min(1, (actual[i] || 0) / c) : 100) + "%";
      if (!actual) fill.style.opacity = "0.35";
      bar.appendChild(fill);
      col.appendChild(el("div", "n", actual ? (actual[i] === undefined ? "" : String(actual[i])) : (c > 99999 ? c.toExponential(0).replace("+", "") : String(c))));
      col.appendChild(bar); col.appendChild(el("div", "x", labels ? labels[i] : String(i)));
      box.appendChild(col);
    });
  }

  /* ---------- 1. the ceiling ---------- */
  var KNOWN3 = { 2: 10, 3: 20, 4: 38, 5: 70, 6: 132, 7: 208, 8: 360, 9: 600, 10: 1250 };
  function renderMoore() {
    var d = +$("moore-d").value, k = +$("moore-k").value, layers = TM.mooreLayers(d, k), total = TM.mooreBound(d, k);
    $("moore-d-out").textContent = d; $("moore-k-out").textContent = k;
    var txt = "At most <span class='big'>" + fmt(total) + "</span> nodes: " + layers.slice(0, 5).join(" + ") + (layers.length > 5 ? " + …" : "") + ".";
    if (d === 3) txt += " Largest known: <b>" + fmt(KNOWN3[k]) + "</b>" + (k === 9 ? " until December 2026, now <b class='warm'>624</b>, the graph on this page." : ".");
    $("moore-result").innerHTML = txt;
    bars($("moore-bars"), layers, d === 3 && k === 9 ? layersFrom(0) : null);
  }
  $("moore-d").addEventListener("input", renderMoore); $("moore-k").addEventListener("input", renderMoore);

  /* ---------- 2. two rings and three rules ---------- */
  function petGraph(n, a, b) { return TM.liftCyclic(2, n, [[0, 0, a], [1, 1, b], [0, 1, 0]]); }
  function describe(an) { return an.connected ? an.diameter + (an.diameter === 1 ? " hop" : " hops") : "never (it falls apart)"; }
  function renderPet() {
    var n = +$("pet-n").value, sa = $("pet-a"), sb = $("pet-b");
    sa.max = Math.floor(n / 2); sb.max = n - 1;
    var a = Math.min(+sa.value, +sa.max), b = Math.min(+sb.value, +sb.max);
    sa.value = a; sb.value = b;
    $("pet-n-out").textContent = n; $("pet-a-out").textContent = a; $("pet-b-out").textContent = b;
    var g = petGraph(n, a, b), an = TM.analyse(g), svg = $("pet-svg"), ns = "http://www.w3.org/2000/svg";
    var pos = function (v) { var ring = v < n ? 0 : 1, x = v % n, t = -Math.PI / 2 + 2 * Math.PI * x / n, r = ring ? 62 : 132; return [160 + r * Math.cos(t), 160 + r * Math.sin(t)]; };
    while (svg.firstChild) svg.removeChild(svg.firstChild);
    var colours = [css("--ink"), css("--accent"), css("--muted")];
    g.edges.forEach(function (e, i) {
      var p = pos(e[0]), q = pos(e[1]), l = document.createElementNS(ns, "line");
      l.setAttribute("x1", p[0]); l.setAttribute("y1", p[1]); l.setAttribute("x2", q[0]); l.setAttribute("y2", q[1]);
      l.setAttribute("stroke", colours[g.rule[i]]); l.setAttribute("stroke-width", g.rule[i] === 2 ? 1.2 : 2); l.setAttribute("stroke-linecap", "round");
      svg.appendChild(l);
    });
    for (var v = 0; v < 2 * n; v++) {
      var p = pos(v), c = document.createElementNS(ns, "circle");
      c.setAttribute("cx", p[0]); c.setAttribute("cy", p[1]); c.setAttribute("r", 5.5);
      c.setAttribute("fill", css("--surface")); c.setAttribute("stroke", css("--ink")); c.setAttribute("stroke-width", 1.6);
      svg.appendChild(c);
    }
    var links = an.minDegree === an.maxDegree ? String(an.minDegree) : an.minDegree + " to " + an.maxDegree;
    var name = "";
    if (n === 5 && b !== 0 && b !== a && b !== n - a && a !== 0) name = " <b class='good'>This is the Petersen graph.</b>";
    $("pet-result").innerHTML = "<b>" + 2 * n + "</b> nodes, <b>" + links + "</b> links at each. Farthest apart: <span class='big'>" + describe(an) + "</span>." + name;
    var all = $("pet-all"), best = Infinity, ds = [];
    for (var bb = 0; bb < n; bb++) { var x = TM.analyse(petGraph(n, a, bb)); ds.push(x.connected ? x.diameter : Infinity); if (x.connected) best = Math.min(best, x.diameter); }
    all.innerHTML = "";
    ds.forEach(function (dd, bb) {
      var c = el("button", "chip" + (dd === best ? " best" : "") + (bb === b ? " cur" : ""), "inner " + bb + ": " + (dd === Infinity ? "falls apart" : dd));
      c.type = "button"; c.addEventListener("click", function () { sb.value = bb; renderPet(); });
      all.appendChild(c);
    });
  }
  ["pet-n", "pet-a", "pet-b"].forEach(function (id) { $(id).addEventListener("input", renderPet); });

  /* ---------- 3. the group ---------- */
  function pairText(x) { var p = G.pair(x); return "(" + p[0] + ", " + p[1] + ")"; }
  function renderGroup() {
    var xu = +$("gx-u").value, xv = +$("gx-v").value, yu = +$("gy-u").value, yv = +$("gy-v").value;
    $("gx-u-out").textContent = xu; $("gx-v-out").textContent = xv; $("gy-u-out").textContent = yu; $("gy-v-out").textContent = yv;
    var x = G.index(xu, xv), y = G.index(yu, yv), xy = G.mul(x, y), yx = G.mul(y, x);
    $("group-result").innerHTML =
      "First " + pairText(x) + ", then " + pairText(y) + ": <span class='big'>" + pairText(xy) + "</span><br>" +
      "First " + pairText(y) + ", then " + pairText(x) + ": <span class='big'>" + pairText(yx) + "</span><br>" +
      (xy === yx ? "The same either way." : "<b class='warm'>Different: here the order matters.</b>") +
      " The step that undoes " + pairText(x) + " is " + pairText(G.inv(x)) + ". Repeating " + pairText(x) + " returns to the start after " + G.orderOf(x) + (G.orderOf(x) === 1 ? " time." : " times.");
  }
  ["gx-u", "gx-v", "gy-u", "gy-v"].forEach(function (id) { $(id).addEventListener("input", renderGroup); });

  /* ---------- 4. the portrait ---------- */
  var gc = $("g-canvas"), gctx = gc.getContext("2d"), view = { rule: -1, flood: null, timer: null };
  var POS = (function () {
    var px = new Float32Array(624), py = new Float32Array(624);
    for (var v = 0; v < 624; v++) {
      var i = (v / 48) | 0, p = v % 48, t = -Math.PI / 2 + 2 * Math.PI * (i + 0.05 + 0.9 * (p + 0.5) / 48) / 13;
      px[v] = 320 + 268 * Math.cos(t); py[v] = 320 + 268 * Math.sin(t);
    }
    return { x: px, y: py };
  })();
  function fitCanvas(c, ratio) {
    var w = c.parentNode.clientWidth || 320, dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    var W = Math.round(w * dpr), H = Math.round(w * ratio * dpr);
    if (c.width !== W || c.height !== H) { c.width = W; c.height = H; c.style.width = w + "px"; c.style.height = Math.round(w * ratio) + "px"; }
    return W;
  }
  function chord(ctx, a, b) {
    var x1 = POS.x[a], y1 = POS.y[a], x2 = POS.x[b], y2 = POS.y[b], mx = (x1 + x2) / 2, my = (y1 + y2) / 2;
    ctx.moveTo(x1, y1); ctx.quadraticCurveTo(320 + (mx - 320) * 0.42, 320 + (my - 320) * 0.42, x2, y2);
  }
  function drawPortrait() {
    var W = fitCanvas(gc, 1), s = W / 640, ctx = gctx, ink = css("--ink"), accent = css("--accent"), warm = css("--warm"), muted = css("--muted");
    ctx.setTransform(s, 0, 0, s, 0, 0); ctx.clearRect(0, 0, 640, 640); ctx.lineCap = "round";
    var f = view.flood, E = g624.edges, i, e;
    ctx.beginPath(); for (i = 0; i < E.length; i++) chord(ctx, E[i][0], E[i][1]);
    ctx.strokeStyle = ink; ctx.globalAlpha = f || view.rule >= 0 ? 0.07 : 0.2; ctx.lineWidth = 0.7; ctx.stroke();
    if (view.rule >= 0 && !f) {
      ctx.beginPath(); for (i = 0; i < E.length; i++) if (g624.rule[i] === view.rule) chord(ctx, E[i][0], E[i][1]);
      ctx.strokeStyle = warm; ctx.globalAlpha = 0.95; ctx.lineWidth = 1.3; ctx.stroke();
    }
    if (f) {
      for (var layer = 1; layer <= f.t; layer++) {
        ctx.beginPath();
        for (i = 0; i < E.length; i++) { e = E[i]; var a = e[0], b = e[1];
          if ((f.parent[b] === a && f.dist[b] === layer) || (f.parent[a] === b && f.dist[a] === layer)) chord(ctx, a, b); }
        ctx.strokeStyle = layer === f.t ? warm : accent; ctx.globalAlpha = layer === f.t ? 0.95 : 0.5; ctx.lineWidth = layer === f.t ? 1.4 : 0.9; ctx.stroke();
      }
    }
    ctx.globalAlpha = 1;
    for (var v = 0; v < 624; v++) {
      var on = f ? f.dist[v] <= f.t : true, fresh = f && f.dist[v] === f.t;
      ctx.beginPath(); ctx.arc(POS.x[v], POS.y[v], f && v === f.src ? 4.2 : fresh ? 2.6 : 1.7, 0, 6.2832);
      ctx.fillStyle = !f ? ink : fresh ? warm : on ? accent : muted; ctx.globalAlpha = on ? 1 : 0.28; ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.fillStyle = muted; ctx.font = "600 13px " + css("--sans"); ctx.textAlign = "center"; ctx.textBaseline = "middle";
    for (i = 0; i < 13; i++) { var t = -Math.PI / 2 + 2 * Math.PI * (i + 0.5) / 13; ctx.fillText(String(i), 320 + 298 * Math.cos(t), 320 + 298 * Math.sin(t)); }
  }
  function showFloodStep() {
    var f = view.flood, reached = 0, lay = [];
    for (var v = 0; v < 624; v++) if (f.dist[v] <= f.t) { reached++; lay[f.dist[v]] = (lay[f.dist[v]] || 0) + 1; }
    var cls = (f.src / 48) | 0;
    $("g-status").innerHTML = "Flood from a node of group " + cls + ". After <b>" + f.t + "</b> " + (f.t === 1 ? "hop" : "hops") + ": <span class='big'>" + reached + "</span> of 624 reached" +
      (f.t === 9 ? ". <b class='good'>Everything, in nine hops.</b>" : " (no network could have reached more than " + fmt(TM.mooreBound(3, f.t)) + ").");
    bars($("g-layers"), TM.mooreLayers(3, 9), lay);
    drawPortrait();
  }
  function flood(src) {
    if (view.timer) clearInterval(view.timer);
    var r = TM.bfs(g624.adj, src);
    view.flood = { src: src, dist: r.dist, parent: r.parent, t: reduced ? 9 : 0 }; view.rule = -1;
    Array.prototype.forEach.call(document.querySelectorAll("#rules-table tbody tr.on"), function (x) { x.classList.remove("on"); });
    showFloodStep();
    if (reduced) return;
    view.timer = setInterval(function () { if (view.flood.t >= 9) { clearInterval(view.timer); view.timer = null; return; } view.flood.t++; showFloodStep(); }, 520);
  }
  function clearFlood() {
    if (view.timer) clearInterval(view.timer);
    view.flood = null; view.timer = null; view.rule = -1;
    $("g-status").textContent = "Point at a rule, or click a node."; $("g-layers").innerHTML = ""; drawPortrait();
  }
  $("g-flood").addEventListener("click", function () { flood((Math.random() * 624) | 0); });
  $("g-clear").addEventListener("click", clearFlood);
  gc.addEventListener("click", function (ev) {
    var r = gc.getBoundingClientRect(), x = (ev.clientX - r.left) * 640 / r.width, y = (ev.clientY - r.top) * 640 / r.height, best = -1, bd = 1e9;
    for (var v = 0; v < 624; v++) { var d = (POS.x[v] - x) * (POS.x[v] - x) + (POS.y[v] - y) * (POS.y[v] - y); if (d < bd) { bd = d; best = v; } }
    if (bd < 40 * 40) flood(best);
  });
  (function () {
    var body = document.querySelector("#rules-table tbody");
    TM.RULES.forEach(function (r, t) {
      var tr = el("tr", "", "<td>" + r[0] + "</td><td>" + r[1] + "</td><td>(" + r[2][0] + ", " + r[2][1] + ")</td>");
      tr.tabIndex = 0;
      var on = function () {
        if (view.flood) clearFlood();
        view.rule = t; Array.prototype.forEach.call(body.children, function (x) { x.classList.toggle("on", x === tr); });
        $("g-status").innerHTML = "Rule " + (t + 1) + " of 20: joins every node of group <b>" + r[0] + "</b> to a node of group <b>" + r[1] + "</b> by the step (" + r[2][0] + ", " + r[2][1] + "): " +
          (r[0] === r[1] ? "<b>24</b> links, pairing up the group’s own nodes." : "<b>48</b> links.");
        drawPortrait();
      };
      tr.addEventListener("mouseenter", on); tr.addEventListener("focus", on); tr.addEventListener("click", on);
      body.appendChild(tr);
    });
  })();

  /* ---------- the check, run by the reader ---------- */
  $("verify-btn").addEventListener("click", function () {
    var out = $("verify-out"); out.innerHTML = "";
    var add = function (text, ok) { var li = el("li", ok === false ? "fail" : ok === null ? "wait" : "", text); out.appendChild(li); return li; };
    var t0 = performance.now(), g = TM.build624(), a = TM.analyse(g), ms = performance.now() - t0;
    add("Built from the 20 rules: <b>" + a.vertices + "</b> nodes and <b>" + a.edges + "</b> links.", a.vertices === 624 && a.edges === 936);
    add("Links at each node: " + (a.minDegree === a.maxDegree ? "exactly <b>" + a.minDegree + "</b> everywhere." : a.minDegree + " to " + a.maxDegree + "."), a.minDegree === 3 && a.maxDegree === 3);
    add("Flooded from each of the 624 nodes in turn. The farthest apart any two nodes are: <b>" + a.diameter + "</b> hops.", a.connected && a.diameter === 9);
    add("Shortest cycle: <b>" + a.girth + "</b>. Mean distance: " + a.meanDistance.toFixed(6) + ". Two-colourable: " + (a.bipartite ? "yes" : "no") + ".", a.girth === 10);
    var pending = add("Fetching the published edge file to compare…", null);
    fetch("data/graph_d3_k9_n624.edges").then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.text(); }).then(function (text) {
      var file = TM.fromEdgeList(text), same = TM.sameEdges(g, file);
      pending.className = same ? "" : "fail";
      pending.innerHTML = "The published edge file has <b>" + file.edges.length + "</b> links, " + (same ? "identical to the ones built from the rules." : "and they DIFFER from the ones built from the rules.");
    }).catch(function () { pending.innerHTML = "The edge file could not be loaded here, so that comparison was skipped. (It works when the page is served over the web.)"; });
    add("All of that took " + ms.toFixed(0) + " ms on this device.", true);
  });

  /* ---------- 5. a search you can run ---------- */
  var TOY = { d: 3, b: 10, m: 11, k: 6 }, toy = { s: null, running: false, T: 1.5, raf: 0, done: false, frame: 0 };
  var tg = $("toy-graph"), tp = $("toy-plot");
  function newToy() {
    toy.s = new TM.Search({ d: TOY.d, b: TOY.b, m: TOY.m, k: TOY.k, T: toy.T, seed: (Date.now() ^ (Math.random() * 1e9)) >>> 0 });
    toy.first = toy.s.score; toy.done = false; drawToy(); toyStatus();
  }
  function toyStatus(extra) {
    var s = toy.s;
    $("toy-status").innerHTML = "Pairs still too far apart: <span class='big " + (s.score === 0 ? "good" : "") + "'>" + s.score + "</span> &nbsp; best so far " + s.best +
      " &nbsp; candidates tried " + fmt(s.evals) + (extra ? "<br>" + extra : "");
  }
  function drawToy() {
    var s = toy.s, g = s.graph(), W = fitCanvas(tg, 1), sc = W / 420, ctx = tg.getContext("2d"), n = TOY.b * TOY.m;
    var pos = function (v) { var i = (v / TOY.m) | 0, x = v % TOY.m, t = 2 * Math.PI * x / TOY.m + i * 0.21, r = 38 + i * 17.5; return [210 + r * Math.cos(t), 210 + r * Math.sin(t)]; };
    ctx.setTransform(sc, 0, 0, sc, 0, 0); ctx.clearRect(0, 0, 420, 420);
    ctx.beginPath(); g.edges.forEach(function (e) { var p = pos(e[0]), q = pos(e[1]); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); });
    ctx.strokeStyle = s.score === 0 ? css("--accent") : css("--ink"); ctx.globalAlpha = s.score === 0 ? 0.75 : 0.32; ctx.lineWidth = 0.8; ctx.stroke();
    ctx.globalAlpha = 1; ctx.fillStyle = s.score === 0 ? css("--accent") : css("--ink");
    for (var v = 0; v < n; v++) { var p = pos(v); ctx.beginPath(); ctx.arc(p[0], p[1], 1.9, 0, 6.2832); ctx.fill(); }
    var Wp = fitCanvas(tp, 0.42), sp = Wp / 520, c2 = tp.getContext("2d"), H = 520 * 0.42, h = s.history, maxE = Math.max(1000, s.evals), top = Math.sqrt(Math.max(toy.first, 1));
    c2.setTransform(sp, 0, 0, sp, 0, 0); c2.clearRect(0, 0, 520, H);
    var X = function (e) { return 34 + (520 - 44) * e / maxE; }, Y = function (v) { return 10 + (H - 34) * (1 - Math.sqrt(v) / top); };
    c2.strokeStyle = css("--line"); c2.lineWidth = 1; c2.font = "11px " + css("--mono"); c2.fillStyle = css("--muted"); c2.textAlign = "right"; c2.textBaseline = "middle";
    [0, 2, 10, 50, 200, 1000].forEach(function (v) { if (v > toy.first) return; c2.beginPath(); c2.moveTo(34, Y(v)); c2.lineTo(510, Y(v)); c2.stroke(); c2.fillText(String(v), 30, Y(v)); });
    c2.textAlign = "right"; c2.textBaseline = "top"; c2.fillText(fmt(maxE), 510, H - 16);
    c2.beginPath(); var stepN = Math.max(1, Math.floor(h.length / 500));
    for (var i = 0; i < h.length; i += stepN) { var x = X(h[i][0]), y = Y(h[i][1]); if (i) c2.lineTo(x, y); else c2.moveTo(x, y); }
    c2.lineTo(X(s.evals), Y(s.score)); c2.strokeStyle = css("--warm"); c2.lineWidth = 1.6; c2.stroke();
  }
  function toyTick() {
    if (!toy.running) return;
    var s = toy.s, t0 = performance.now(), cap = toy.T > 0 ? 6000000 : 2000000;
    while (performance.now() - t0 < 14 && s.score > 0 && s.evals < cap) s.run(300);
    if (++toy.frame % 3 === 0 || s.score === 0) drawToy();
    if (s.score === 0) {
      var a = TM.analyse(s.graph()); toy.running = false; toy.done = true; $("toy-run").textContent = "Run";
      toyStatus("<b class='good'>Found.</b> Checked by flooding from every node: " + a.vertices + " nodes, at most " + a.maxDegree + " links each, farthest apart " + a.diameter + " hops.");
      return;
    }
    if (s.evals >= cap) {
      toy.running = false; $("toy-run").textContent = "Run"; drawToy();
      toyStatus(toy.T > 0 ? "Not this time. Press “New random start” and run again." : "<b class='warm'>Stuck " + s.best + " short.</b> More time will not help. Switch to warm and press Run: it starts moving again.");
      return;
    }
    toyStatus(); toy.raf = requestAnimationFrame(toyTick);
  }
  $("toy-run").addEventListener("click", function () {
    if (toy.done) newToy();
    toy.running = !toy.running; this.textContent = toy.running ? "Pause" : "Run";
    if (toy.running) { if (toy.s.evals >= (toy.T > 0 ? 6000000 : 2000000)) { toy.s.evals = 0; toy.s.history = [[0, toy.s.score]]; } toy.raf = requestAnimationFrame(toyTick); }
  });
  $("toy-reset").addEventListener("click", function () { toy.running = false; $("toy-run").textContent = "Run"; newToy(); });
  Array.prototype.forEach.call(document.querySelectorAll("[data-toy-temp]"), function (b) {
    b.addEventListener("click", function () {
      toy.T = +b.getAttribute("data-toy-temp"); if (toy.s) toy.s.T = toy.T;
      Array.prototype.forEach.call(document.querySelectorAll("[data-toy-temp]"), function (x) { x.setAttribute("aria-pressed", String(x === b)); });
    });
  });

  /* ---------- the outer loop ---------- */
  var STEPS = [
    ["Build the checker; run it on nine published records", "9 of 9 match", "trust the yardstick", ""],
    ["Treat two hops as a covering problem", "finds the known best, nothing new", "drop it", ""],
    ["Lifts on a clock, scored on machine words", "ties the current 208-node record for seven hops, from scratch, in 30 seconds", "aim at older records", ""],
    ["The same, against the 2008 record of 600", "<span class='score'>20 short</span> at 616 nodes", "improve the search", ""],
    ["Two changes per move, reheating", "<span class='score'>10 short</span>", "tune the temperature", ""],
    ["A steady warm temperature", "<span class='score'>6 short</span>, then a flat line", "add kicks", ""],
    ["Kicks from the best state", "<span class='score'>4 short</span>", "let it wander", ""],
    ["Basin hopping", "<span class='score'>2 short</span>, on every run", "ask what the near misses share", ""],
    ["Look at the near misses themselves", "all eleven use one of two layouts", "small enough to settle exactly", "turn"],
    ["Try all 4.4 billion settings of the best layout", "proved: <span class='score'>2 short</span> is the best possible", "change the family", "turn"],
    ["The same construction with positions that do not commute", "<span class='score'>4 short</span> at 624 nodes, with a third of the effort", "sweep such families", ""],
    ["55 families, longer runs on the best", "4 to 14 short, and the 4 proved best for its layout", "stop guessing", ""],
    ["Measure the symmetry of the 2008 record itself", "10 groups of 60, over one particular position system", "search in that family", "turn"],
    ["Calibrate: rebuild the old record from scratch", "3 of 8 runs build a 600-node network, the fastest in 14 seconds", "try its relatives above 600", "turn"],
    ["21 relatives, 612 to 640 nodes", "one is <span class='score'>2 short</span> at 624 after 300 seconds", "give it 8 runs", ""],
    ["8 runs of 9 minutes", "3 of 8 reach <span class='score'>zero</span>: 624 nodes, three links, nine hops", "verify, rebuild, write up", "win"]
  ];
  (function () {
    var list = $("timeline-list");
    list.appendChild(el("li", "head", "<span></span><span>tried</span><span>what the score said</span><span>next</span>"));
    STEPS.forEach(function (r, i) { list.appendChild(el("li", r[3], "<span class='k'>" + i + "</span><span>" + r[0] + "</span><span>" + r[1] + "</span><span>" + r[2] + "</span>")); });
  })();

  /* ---------- start ---------- */
  function redrawAll() { drawPortrait(); if (toy.s) drawToy(); }
  renderMoore(); renderPet(); renderGroup(); newToy(); drawPortrait();
  var resizeT = 0;
  window.addEventListener("resize", function () { clearTimeout(resizeT); resizeT = setTimeout(redrawAll, 60); });
  if (window.matchMedia) { var mq = window.matchMedia("(prefers-color-scheme: dark)"); if (mq.addEventListener) mq.addEventListener("change", function () { renderPet(); redrawAll(); }); }
})();
