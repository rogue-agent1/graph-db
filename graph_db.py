#!/usr/bin/env python3
"""In-memory property graph database with Cypher-like queries."""
import sys
from collections import defaultdict

class GraphDB:
    def __init__(self):
        self.nodes = {}; self.edges = []; self.next_id = 0
        self.adj = defaultdict(list); self.radj = defaultdict(list)
    def add_node(self, label="", **props):
        nid = self.next_id; self.next_id += 1
        self.nodes[nid] = {"id":nid,"label":label,**props}; return nid
    def add_edge(self, src, dst, rel="", **props):
        eid = len(self.edges)
        self.edges.append({"id":eid,"src":src,"dst":dst,"rel":rel,**props})
        self.adj[src].append(eid); self.radj[dst].append(eid); return eid
    def find_nodes(self, label=None, **props):
        results = []
        for n in self.nodes.values():
            if label and n.get("label") != label: continue
            if all(n.get(k)==v for k,v in props.items()): results.append(n)
        return results
    def neighbors(self, nid, rel=None, direction="out"):
        eids = self.adj[nid] if direction=="out" else self.radj[nid]
        results = []
        for eid in eids:
            e = self.edges[eid]
            if rel and e["rel"] != rel: continue
            target = e["dst"] if direction=="out" else e["src"]
            results.append((self.nodes[target], e))
        return results
    def shortest_path(self, src, dst):
        from collections import deque
        q = deque([(src, [src])]); visited = {src}
        while q:
            node, path = q.popleft()
            if node == dst: return path
            for eid in self.adj[node]:
                target = self.edges[eid]["dst"]
                if target not in visited: visited.add(target); q.append((target, path+[target]))
        return None

def main():
    g = GraphDB()
    alice = g.add_node("Person", name="Alice"); bob = g.add_node("Person", name="Bob")
    charlie = g.add_node("Person", name="Charlie"); py = g.add_node("Skill", name="Python")
    g.add_edge(alice, bob, "KNOWS"); g.add_edge(bob, charlie, "KNOWS")
    g.add_edge(alice, py, "HAS_SKILL"); g.add_edge(charlie, py, "HAS_SKILL")
    print(f"People: {[n['name'] for n in g.find_nodes('Person')]}")
    print(f"Alice knows: {[n['name'] for n,_ in g.neighbors(alice, 'KNOWS')]}")
    path = g.shortest_path(alice, charlie)
    print(f"Alice->Charlie: {[g.nodes[n]['name'] for n in path]}")

if __name__ == "__main__": main()
