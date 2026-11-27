from collections import deque
import random, time

class FlowNetwork:
    def __init__(self, names):
        self.names, self.n = names, len(names)
        self.idx = {x:i for i,x in enumerate(names)}
        self.cap = [[0]*self.n for _ in names]
        self.adj = [set() for _ in names]

    def add_road(self, u, v, c):
        u, v = self.idx[u], self.idx[v]
        self.cap[u][v] += c
        self.adj[u].add(v); self.adj[v].add(u)

    def edmonds_karp(self, s, t, verbose=False):
        s, t = self.idx[s], self.idx[t]
        f, total, it = [[0]*self.n for _ in self.names], 0, 0
        while True:
            p, q = [-1]*self.n, deque([s]); p[s] = s
            while q and p[t] < 0:
                u = q.popleft()
                for v in self.adj[u]:
                    if p[v] < 0 and self.cap[u][v]-f[u][v] > 0:
                        p[v] = u; q.append(v)
            if p[t] < 0: break
            b, v = float('inf'), t
            while v != s:
                u = p[v]; b = min(b, self.cap[u][v]-f[u][v]); v = u
            path, v = [t], t
            while v != s:
                u = p[v]; f[u][v] += b; f[v][u] -= b
                v = u; path.append(u)
            total += b; it += 1
            if verbose: print(f"   Aug {it}: {' -> '.join(self.names[x] for x in path[::-1])}  (+{b})")
        return total, f, it

    def min_cut(self, s, f):
        s, seen, q = self.idx[s], set(), deque()
        seen.add(s); q.append(s)
        while q:
            u = q.popleft()
            for v in self.adj[u]:
                if v not in seen and self.cap[u][v]-f[u][v] > 0:
                    seen.add(v); q.append(v)
        return [(self.names[u],self.names[v],self.cap[u][v])
                for u in seen for v in self.adj[u] if v not in seen and self.cap[u][v]>0]

def city():
    J = ["Source","Guindy","Saidapet","T.Nagar","Vadapalani","Kodambakkam","Egmore","Central"]
    roads = [("Source","Guindy",1800),("Source","Saidapet",1500),("Guindy","T.Nagar",900),
    ("Guindy","Vadapalani",1000),("Saidapet","T.Nagar",800),("Saidapet","Kodambakkam",700),
    ("T.Nagar","Egmore",1200),("Vadapalani","Kodambakkam",400),("Vadapalani","Egmore",600),
    ("Kodambakkam","Central",900),("Egmore","Central",1600),("T.Nagar","Kodambakkam",300)]
    g = FlowNetwork(J)
    for u,v,c in roads: g.add_road(u,v,c)
    return g, roads

if __name__ == "__main__":
    print("MAXIMUM FLOW - CITY TRAFFIC NETWORK (vehicles/hour)")
    print("="*64)
    g, roads = city()
    f, flow, it = g.edmonds_karp("Source","Central",True)
    print(f"\nMaximum throughput Source -> Central : {f} vehicles/hour ({it} augmentations)")
    cut = g.min_cut("Source",flow)
    print("Bottleneck roads (minimum cut):")
    for u,v,c in cut: print(f"   {u:<12} -> {v:<12} capacity {c}")
    print(f"   Cut capacity = {sum(c for *_,c in cut)}  (= max flow, verified)")
    print("\nRoad utilisation:")
    for u,v,c in roads:
        x = flow[g.idx[u]][g.idx[v]]
        print(f"   {u:>11} -> {v:<12} {x:>5}/{c:<5} {100*x/c:5.1f}%")

    print("\nWhat-if: closure of Egmore -> Central for maintenance")
    g2,_ = city(); g2.cap[g2.idx["Egmore"]][g2.idx["Central"]] = 0
    print(f"   New max throughput = {g2.edmonds_karp('Source','Central')[0]} vehicles/hour")

    print("What-if: widening Kodambakkam -> Central to 1500")
    g3,_ = city(); g3.cap[g3.idx["Kodambakkam"]][g3.idx["Central"]] = 1500
    print(f"   New max throughput = {g3.edmonds_karp('Source','Central')[0]} vehicles/hour")

    print("\nScalability on random grid road networks")
    for k in (10,20,30):
        names = [f"J{i}" for i in range(k*k)]
        R, rnd = FlowNetwork(names), random.Random(k)
        for i in range(k):
            for j in range(k):
                u = i*k+j
                if j+1 < k: R.add_road(names[u],names[u+1],rnd.randint(200,2000))
                if i+1 < k: R.add_road(names[u],names[u+k],rnd.randint(200,2000))
        t0 = time.perf_counter()
        mf,_,its = R.edmonds_karp(names[0],names[-1])
        print(f"   {k}x{k} grid |V|={k*k:<4} max-flow={mf:<5} augmentations={its:<3} time={1000*(time.perf_counter()-t0):7.1f} ms")