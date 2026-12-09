import sys, networkx as nx
def load(p):
    rows=[l.strip() for l in open(p) if l.strip()]
    G=nx.Graph(); G.add_nodes_from(range(len(rows)))
    for i,r in enumerate(rows):
        for j,ch in enumerate(r):
            if ch=='1' and i<j: G.add_edge(i,j)
    return G
gs=[load(p) for p in sys.argv[1:]]
for i in range(len(gs)):
    for j in range(i+1,len(gs)):
        print(sys.argv[1+i].split('/')[-1], 'vs', sys.argv[1+j].split('/')[-1], 'isomorphic:', nx.is_isomorphic(gs[i],gs[j]),
              '| degree seqs', sorted(d for _,d in gs[i].degree())==sorted(d for _,d in gs[j].degree()),
              '| triangles', sum(nx.triangles(gs[i]).values())//3, sum(nx.triangles(gs[j]).values())//3)
