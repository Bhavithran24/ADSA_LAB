
import heapq, random, time
INF = float("inf")

def bellman(n, edges, s):
    d = [INF]*n
    d[s] = 0
    for _ in range(n-1):
        for u,v,w in edges:
            if d[u]+w < d[v]: d[v] = d[u]+w
    for u,v,w in edges:
        if d[u]+w < d[v]: return None
    return d

def dijkstra(n, adj, s):
    d, q = [INF]*n, [(0,s)]
    d[s] = 0
    while q:
        x,u = heapq.heappop(q)
        if x > d[u]: continue
        for v,w in adj[u]:
            if x+w < d[v]:
                d[v] = x+w
                heapq.heappush(q,(d[v],v))
    return d

def johnson(n, edges):
    h = bellman(n+1, edges+[(n,v,0) for v in range(n)], n)
    if h is None: return None,None
    adj = [[] for _ in range(n)]
    for u,v,w in edges: adj[u].append((v,w+h[u]-h[v]))
    D = [[dijkstra(n,adj,u)[v]-h[u]+h[v]
          if dijkstra(n,adj,u)[v] < INF else INF
          for v in range(n)] for u in range(n)]
    return D,h

def floyd(n, edges):
    d = [[0 if i==j else INF for j in range(n)] for i in range(n)]
    for u,v,w in edges: d[u][v] = min(d[u][v],w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                d[i][j] = min(d[i][j],d[i][k]+d[k][j])
    return d

if __name__ == "__main__":
    print("JOHNSON'S ALGORITHM - ALL PAIRS SHORTEST PATHS")
    print("="*62)
    n = 5
    edges = [(0,1,3),(0,2,8),(0,4,-4),(1,3,1),(1,4,7),
             (2,1,4),(3,0,2),(3,2,-5),(4,3,6)]

    D,h = johnson(n,edges)
    print("CLRS example graph (5 vertices, 9 edges, negative weights)")
    print("Potentials h(v):",h[:n])
    print("Distance matrix:")
    print("      "+"".join(f"{j:>6}" for j in range(n)))
    for i in range(n):
        print(f"{i:>4}  "+"".join(f"{x:>6}" for x in D[i]))

    neg = edges+[(4,0,-10)]
    print("\nAdding edge 4->0 (w=-10):",
          "NEGATIVE CYCLE DETECTED" if johnson(n,neg)[0] is None else "ok")

    print("\nSparse random graphs (m = 4n), Johnson vs Floyd-Warshall")
    print(f"{'n':>5} | {'m':>6} | {'Johnson ms':>10} | {'Floyd ms':>9} | match")

    for n in (100,200,400):
        r = random.Random(n)
        p = [r.randint(0,30) for _ in range(n)]
        es = set()
        while len(es)<4*n:
            u,v = r.randrange(n),r.randrange(n)
            if u!=v: es.add((u,v))
        e = [(u,v,r.randint(0,15)+p[u]-p[v]) for u,v in es]

        t = time.perf_counter()
        DJ,_ = johnson(n,e)
        tj = (time.perf_counter()-t)*1000

        t = time.perf_counter()
        DF = floyd(n,e)
        tf = (time.perf_counter()-t)*1000

        negs = sum(w<0 for u,v,w in e)
        print(f"{n:>5} | {len(e):>6} | {tj:>10.1f} | {tf:>9.1f} | {DJ==DF}  ({negs} negative edges)")
