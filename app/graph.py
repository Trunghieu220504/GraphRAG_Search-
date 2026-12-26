from collections import defaultdict, deque
from time import perf_counter

from .common import norm


class Graph:
    def __init__(self, facts, aliases):
        self.facts = sorted(facts, key=lambda f: f["id"])
        self.aliases = aliases
        self.adj = defaultdict(list)
        for f in self.facts:
            a, b = norm(f["s"]), norm(f["o"])
            self.adj[a].append((b, f))
            self.adj[b].append((a, f))

    def link(self, names):
        keys = {norm(self.aliases.get(norm(x), x)) for x in names}
        return sorted(keys.intersection(self.adj))

    def search(self, names, relations=(), depth=2, limit=15):
        roots = self.link(names)
        start = perf_counter()
        queue = deque((x, []) for x in roots)
        seen = set(roots)
        hits, trace = {}, []
        scanned = 0
        while queue and len(hits) < limit:
            node, path = queue.popleft()
            trace.append({"node": node, "hop": len(path)})
            if len(path) >= depth:
                continue
            for neighbor, edge in self.adj[node]:
                scanned += 1
                if relations and edge["r"] not in relations:
                    continue
                key = edge["id"]
                if key in hits:
                    continue
                route = path + [key]
                hits[key] = dict(edge, path=route)
                if neighbor not in seen:
                    seen.add(neighbor)
                    queue.append((neighbor, route))
                if len(hits) >= limit:
                    break
        return dict(roots=roots, trace=trace, scanned=scanned, visited=len(seen),
                    evidence=list(hits.values()), bfs_ms=(perf_counter()-start)*1000)

    def stats(self):
        remaining = set(self.adj)
        sizes = []
        while remaining:
            stack = [remaining.pop()]
            size = 0
            while stack:
                node = stack.pop()
                size += 1
                for other, _ in self.adj[node]:
                    if other in remaining:
                        remaining.remove(other)
                        stack.append(other)
            sizes.append(size)
        return dict(nodes=len(self.adj), facts=len(self.facts), components=len(sizes),
                    lcc=max(sizes, default=0)/max(len(self.adj), 1))
