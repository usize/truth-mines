/* node docs/js/test-core.js : checks the page's arithmetic against the repository's own numbers. */
const fs = require("fs"), path = require("path"), TM = require("./core.js");
let fails = 0;
const ok = (name, cond, extra) => { if (!cond) fails++; console.log((cond ? "ok   " : "FAIL ") + name + (extra ? "  " + extra : "")); };
const G = TM.G;
let assoc = true;
for (let a = 0; a < 48 && assoc; a++) for (let b = 0; b < 48; b++) for (let c = 0; c < 48; c++) if (G.mul(G.mul(a, b), c) !== G.mul(a, G.mul(b, c))) { assoc = false; break; }
ok("group: associative, identity 0", assoc && [...Array(48).keys()].every(x => G.mul(0, x) === x && G.mul(x, 0) === x));
ok("group: (1,0)(0,1) = (1,1) and (0,1)(1,0) = (1,2)", G.mul(G.index(1, 0), G.index(0, 1)) === G.index(1, 1) && G.mul(G.index(0, 1), G.index(1, 0)) === G.index(1, 2));
ok("group: (3,2)(5,1) = (8,2), (5,1)(3,2) = (8,1)", G.mul(G.index(3, 2), G.index(5, 1)) === G.index(8, 2) && G.mul(G.index(5, 1), G.index(3, 2)) === G.index(8, 1));
const invol = [...Array(48).keys()].filter(x => x && G.mul(x, x) === 0);
ok("group: the only element of order 2 is (8,0)", invol.length === 1 && invol[0] === G.index(8, 0));
ok("group: inverse of (1,1) is (15,1); order of (2,1) is 24", G.inv(G.index(1, 1)) === G.index(15, 1) && G.orderOf(G.index(2, 1)) === 24);
const t0 = Date.now(), g = TM.build624(), a = TM.analyse(g), ms = Date.now() - t0;
ok("624 graph: 624 vertices, 936 edges, every degree 3", a.vertices === 624 && a.edges === 936 && a.minDegree === 3 && a.maxDegree === 3);
ok("624 graph: connected, diameter 9, radius 9", a.connected && a.diameter === 9 && a.radius === 9);
ok("624 graph: girth 10, not bipartite, mean distance 6.985924", a.girth === 10 && !a.bipartite && Math.abs(a.meanDistance - 6.985924) < 1e-6, a.meanDistance.toFixed(6) + " (" + ms + " ms)");
const file = path.join(__dirname, "../../degree-diameter/results/d3_k9_n624/graph_d3_k9_n624.edges");
if (fs.existsSync(file)) ok("624 graph: identical to the repository's edge file", TM.sameEdges(g, TM.fromEdgeList(fs.readFileSync(file, "utf8"))));
const pet = TM.analyse(TM.liftCyclic(2, 5, [[0, 0, 1], [1, 1, 2], [0, 1, 0]]));
ok("Petersen graph from three rules: 10 vertices, 15 edges, diameter 2, girth 5", pet.vertices === 10 && pet.edges === 15 && pet.diameter === 2 && pet.girth === 5);
const prism = TM.analyse(TM.liftCyclic(2, 5, [[0, 0, 1], [1, 1, 1], [0, 1, 0]]));
ok("same rules with both loops labelled 1: a prism of diameter 3", prism.diameter === 3);
ok("Moore bound: (3,2) = 10, (3,9) = 1534, (7,2) = 50", TM.mooreBound(3, 2) === 10 && TM.mooreBound(3, 9) === 1534 && TM.mooreBound(7, 2) === 50);
const layers = i => { const d = TM.bfs(g.adj, 48 * i).dist, h = []; d.forEach(x => h[x] = (h[x] || 0) + 1); return h; };
console.log("layers from class 0:", layers(0).join(" "), "  Moore tree:", TM.mooreLayers(3, 9).join(" "));
const distinct = new Set([...Array(13).keys()].map(i => layers(i).join(" ")));
console.log("distinct layer profiles over the 13 classes:", distinct.size); distinct.forEach(x => console.log("   ", x));
if (process.argv[2] === "search") {
  for (const [b, m, k] of [[8, 12, 6], [6, 14, 6], [8, 13, 6], [6, 9, 5], [4, 13, 5], [6, 10, 5], [8, 8, 5]]) {
    for (const T of [1.5, 0]) {
      const res = [];
      for (let seed = 1; seed <= 5; seed++) {
        const s = new TM.Search({ d: 3, b, m, k, T, seed }), t = Date.now();
        while (s.score > 0 && s.evals < 600000) s.run(2000);
        res.push((s.score ? "stuck@" + s.best : "found") + " " + s.evals + "ev " + (Date.now() - t) + "ms");
      }
      console.log(`search d=3 b=${b} m=${m} k=${k} n=${b * m} T=${T}: ` + res.join(" | "));
    }
  }
}
console.log(fails ? fails + " FAILED" : "all checks passed");
process.exit(fails ? 1 : 0);
