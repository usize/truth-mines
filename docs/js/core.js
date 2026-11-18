/* The Truth Mines: the mathematics of the explainer page, with no page in it.
 * Everything here is plain arithmetic on arrays, so the same file runs in a browser and in Node
 * (node docs/js/test-core.js checks it against the numbers in the repository). */
(function (root) {
  "use strict";

  /* ---------- the group of order 48: pairs (u, v), u on a clock of 16, v on a ring of 3 ---------- */
  // (u, v)(u', v') = (u + u' mod 16, v * 2^u' + v' mod 3); the element (u, v) has index 3u + v
  var G = {
    order: 48,
    mul: function (x, y) {
      var u = (x / 3) | 0, v = x % 3, u2 = (y / 3) | 0, v2 = y % 3;
      return ((u + u2) % 16) * 3 + ((v * (u2 % 2 ? 2 : 1) + v2) % 3);
    },
    inv: function (x) { for (var y = 0; y < 48; y++) if (G.mul(x, y) === 0) return y; return -1; },
    orderOf: function (x) { var k = 1, y = x; while (y !== 0) { y = G.mul(y, x); k++; } return k; },
    pair: function (x) { return [(x / 3) | 0, x % 3]; },
    index: function (u, v) { return 3 * u + v; }
  };

  /* ---------- the 624-vertex graph: 13 classes, 20 rules (i, j, s): join (i, x) to (j, x*s) ---------- */
  var RULES = [
    [0, 10, [6, 1]], [0, 1, [4, 2]], [0, 5, [9, 0]], [1, 11, [10, 1]], [1, 9, [2, 0]],
    [2, 3, [15, 0]], [2, 12, [6, 0]], [2, 8, [14, 1]], [3, 9, [11, 2]], [3, 12, [3, 1]],
    [4, 7, [15, 2]], [4, 11, [15, 1]], [4, 7, [4, 0]], [5, 6, [3, 0]], [5, 8, [7, 2]],
    [6, 10, [1, 2]], [6, 7, [6, 1]], [8, 11, [7, 1]], [9, 12, [11, 2]],
    [10, 10, [8, 0]]
  ];

  function emptyGraph(n) { var adj = new Array(n); for (var i = 0; i < n; i++) adj[i] = []; return { n: n, adj: adj, edges: [], rule: [] }; }
  function addEdge(g, seen, a, b, tag) {
    if (a === b) return;
    var key = a < b ? a * g.n + b : b * g.n + a;
    if (seen[key]) return;
    seen[key] = true;
    g.adj[a].push(b); g.adj[b].push(a);
    g.edges.push(a < b ? [a, b] : [b, a]); g.rule.push(tag);
  }
  function build624() {
    var g = emptyGraph(13 * 48), seen = {};
    RULES.forEach(function (r, t) {
      var s = G.index(r[2][0], r[2][1]);
      for (var x = 0; x < 48; x++) addEdge(g, seen, 48 * r[0] + x, 48 * r[1] + G.mul(x, s), t);
    });
    return g;
  }
  // a lift over a clock of size m: rules [i, j, s] join (i, x) to (j, x + s mod m); vertex (i, x) is m*i + x
  function liftCyclic(b, m, rules) {
    var g = emptyGraph(b * m), seen = {};
    rules.forEach(function (r, t) { for (var x = 0; x < m; x++) addEdge(g, seen, m * r[0] + x, m * r[1] + ((x + r[2]) % m + m) % m, t); });
    return g;
  }
  function fromEdgeList(text) {
    var pairs = [], n = 0;
    text.split(/\n/).forEach(function (line) {
      var p = line.trim().split(/\s+/);
      if (p.length >= 2 && p[0] !== "") { var a = +p[0], b = +p[1]; pairs.push([a, b]); n = Math.max(n, a + 1, b + 1); }
    });
    var g = emptyGraph(n), seen = {};
    pairs.forEach(function (e) { addEdge(g, seen, e[0], e[1], 0); });
    return g;
  }
  function sameEdges(g1, g2) {
    if (g1.n !== g2.n || g1.edges.length !== g2.edges.length) return false;
    var set = {};
    g1.edges.forEach(function (e) { set[e[0] * g1.n + e[1]] = true; });
    return g2.edges.every(function (e) { return set[e[0] * g1.n + e[1]]; });
  }

  /* ---------- checking: breadth-first search from every vertex ---------- */
  function bfs(adj, s) {
    var n = adj.length, dist = new Int32Array(n).fill(-1), par = new Int32Array(n).fill(-1), order = [s];
    dist[s] = 0;
    for (var h = 0; h < order.length; h++) {
      var u = order[h], nb = adj[u];
      for (var i = 0; i < nb.length; i++) { var w = nb[i]; if (dist[w] < 0) { dist[w] = dist[u] + 1; par[w] = u; order.push(w); } }
    }
    return { dist: dist, parent: par, order: order };
  }
  function analyse(g) {
    var n = g.n, adj = g.adj, diam = 0, rad = Infinity, girth = Infinity, connected = true, total = 0;
    var minDeg = Infinity, maxDeg = 0, ecc = new Int32Array(n), hist = [];
    for (var v = 0; v < n; v++) { minDeg = Math.min(minDeg, adj[v].length); maxDeg = Math.max(maxDeg, adj[v].length); }
    for (var s = 0; s < n; s++) {
      var r = bfs(adj, s), dist = r.dist, par = r.parent, ord = r.order;
      if (ord.length < n) connected = false;
      var e = dist[ord[ord.length - 1]];
      ecc[s] = e; if (e > diam) diam = e; if (e < rad) rad = e;
      for (var t = 0; t < ord.length; t++) {
        var u = ord[t], du = dist[u]; total += du; hist[du] = (hist[du] || 0) + 1;
        var nb = adj[u];
        for (var i = 0; i < nb.length; i++) { var w = nb[i]; if (par[u] !== w && par[w] !== u) { var c = du + dist[w] + 1; if (c < girth) girth = c; } }
      }
    }
    var side = new Int8Array(n).fill(-1), bip = true, q = [0]; side[0] = 0;
    for (var h = 0; h < q.length && bip; h++) { var a = q[h]; adj[a].forEach(function (b) { if (side[b] < 0) { side[b] = 1 - side[a]; q.push(b); } else if (side[b] === side[a]) bip = false; }); }
    return { vertices: n, edges: g.edges.length, minDegree: minDeg, maxDegree: maxDeg, connected: connected, diameter: diam, radius: rad,
             girth: girth, bipartite: bip, meanDistance: total / (n * (n - 1)), eccentricity: ecc, pairsAtDistance: hist };
  }
  function mooreBound(d, k) { var s = 1, layer = d; for (var i = 1; i <= k; i++) { s += layer; layer *= d - 1; } return s; }
  function mooreLayers(d, k) { var out = [1], layer = d; for (var i = 1; i <= k; i++) { out.push(layer); layer *= d - 1; } return out; }

  /* ---------- a small annealing search over lifts on a clock (the inner loop, in miniature) ---------- */
  // Each base vertex has d link ends; ends are paired; each pair carries a shift on a clock of size m (m <= 30).
  function Search(opts) {
    this.d = opts.d; this.b = opts.b; this.m = opts.m; this.k = opts.k; this.T = opts.T;
    this.D = this.d * this.b; this.mask = this.m === 32 ? 0xffffffff : ((1 << this.m) - 1) >>> 0;
    this.mate = new Int32Array(this.D); this.volt = new Int32Array(this.D);
    this.seed = (opts.seed || 1) >>> 0; this.evals = 0; this.accepted = 0; this.history = [];
    this.reset();
  }
  Search.prototype.rand = function () {           // mulberry32: small, seedable, good enough here
    var t = (this.seed += 0x6D2B79F5) >>> 0;
    t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  Search.prototype.rint = function (n) { return (this.rand() * n) | 0; };
  Search.prototype.reset = function () {
    var D = this.D, perm = [], i;
    for (i = 0; i < D; i++) perm.push(i);
    for (i = D - 1; i > 0; i--) { var j = this.rint(i + 1), t = perm[i]; perm[i] = perm[j]; perm[j] = t; }
    i = 0;
    if (D & 1) { this.mate[perm[0]] = perm[0]; this.volt[perm[0]] = this.m / 2; i = 1; }
    for (; i + 1 < D; i += 2) { var s = this.rint(this.m); this.join(perm[i], perm[i + 1], s); }
    this.score = this.evaluate(); this.best = this.score; this.evals = 0; this.accepted = 0; this.history = [[0, this.score]];
  };
  Search.prototype.join = function (a, c, s) { this.mate[a] = c; this.mate[c] = a; this.volt[a] = s; this.volt[c] = (this.m - s) % this.m; };
  Search.prototype.rot = function (x, s) { return s === 0 ? x : (((x << s) | (x >>> (this.m - s))) & this.mask) >>> 0; };
  // pairs short: over the b starting vertices (i, 0), how many vertices are more than k steps away
  Search.prototype.evaluate = function () {
    var b = this.b, d = this.d, k = this.k, m = this.m, far = 0, reach = new Uint32Array(b), next = new Uint32Array(b);
    for (var src = 0; src < b; src++) {
      reach.fill(0); reach[src] = 1;
      for (var step = 0; step < k; step++) {
        next.set(reach);
        for (var i = 0; i < b; i++) {
          var x = reach[i]; if (!x) continue;
          for (var t = i * d; t < i * d + d; t++) { var j = (this.mate[t] / d) | 0; next[j] |= this.rot(x, this.volt[t]); }
        }
        var tmp = reach; reach = next; next = tmp;
      }
      for (var c = 0; c < b; c++) { var y = reach[c], n = 0; while (y) { y &= y - 1; n++; } far += m - n; }
    }
    this.evals++;
    return far;
  };
  // one proposal: change a shift, or swap the partners of two pairs; keep it or undo it
  Search.prototype.step = function () {
    var D = this.D, m = this.m, undo = [], self = this;
    function save(a) { undo.push(a, self.mate[a], self.volt[a]); }
    var a = this.rint(D), a2 = this.mate[a];
    if (this.rand() < 0.5) {
      if (a === a2) return;
      save(a); save(a2); this.join(a, a2, this.rint(m));
      if (this.rand() < 0.25) { var e = this.rint(D), e2 = this.mate[e]; if (e !== e2 && e !== a && e !== a2) { save(e); save(e2); this.join(e, e2, this.rint(m)); } }
    } else {
      var c = this.rint(D), c2 = this.mate[c];
      if (c === a || c === a2 || a === a2 || c === c2) return;
      var va = this.volt[a], vc = this.volt[c];
      save(a); save(a2); save(c); save(c2);
      this.join(a, c2, this.rand() < 0.25 ? this.rint(m) : va); this.join(c, a2, this.rand() < 0.25 ? this.rint(m) : vc);
    }
    var s = this.evaluate(), rise = s - this.score;
    if (rise <= 0 || (this.T > 0 && this.rand() < Math.exp(-rise / this.T))) {
      this.score = s; this.accepted++; if (s < this.best) this.best = s;
    } else {
      for (var i = undo.length - 3; i >= 0; i -= 3) { this.mate[undo[i]] = undo[i + 1]; this.volt[undo[i]] = undo[i + 2]; }
    }
  };
  Search.prototype.run = function (steps) {
    for (var i = 0; i < steps && this.score > 0; i++) this.step();
    this.history.push([this.evals, this.score]);
    return this.score;
  };
  Search.prototype.rules = function () {
    var out = [];
    for (var t = 0; t < this.D; t++) { var mt = this.mate[t]; if (mt > t || mt === t) out.push([(t / this.d) | 0, (mt / this.d) | 0, this.volt[t]]); }
    return out;
  };
  Search.prototype.graph = function () { return liftCyclic(this.b, this.m, this.rules()); };

  var api = { G: G, RULES: RULES, build624: build624, liftCyclic: liftCyclic, fromEdgeList: fromEdgeList, sameEdges: sameEdges,
              bfs: bfs, analyse: analyse, mooreBound: mooreBound, mooreLayers: mooreLayers, Search: Search };
  if (typeof module !== "undefined" && module.exports) module.exports = api; else root.TM = api;
})(typeof window !== "undefined" ? window : this);
