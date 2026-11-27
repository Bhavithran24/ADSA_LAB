import random, time

class Node:
    def __init__(self, s, e):
        self.s, self.e, self.ch, self.link, self.idx = s, e, {}, None, -1

class SuffixTree:
    def __init__(self, text):
        self.t, self.n, self.end = text + "$", len(text) + 1, [-1]
        self.root = Node(-1, [-1]); self.root.link = self.root
        self.build(); self.label()

    def length(self, x): return x.e[0] - x.s + 1

    def build(self): 
        t, r = self.t, self.root
        node, edge, length, rem = r, -1, 0, 0
        for i in range(self.n):
            self.end[0] = i; rem += 1; last = None
            while rem:
                if not length: edge = i
                c = t[edge]
                if c not in node.ch:
                    node.ch[c] = Node(i, self.end)
                    if last: last.link = node; last = None
                else:
                    nxt = node.ch[c]; el = self.length(nxt)
                    if length >= el:
                        edge += el; length -= el; node = nxt; continue
                    if t[nxt.s + length] == t[i]:
                        if last and node != r: last.link = node; last = None
                        length += 1; break
                    split = Node(nxt.s, [nxt.s + length - 1])
                    node.ch[c] = split
                    split.ch[t[i]] = Node(i, self.end)
                    nxt.s += length; split.ch[t[nxt.s]] = nxt
                    split.link = r
                    if last: last.link = split
                    last = split
                rem -= 1
                if node == r and length:
                    length -= 1; edge = i - rem + 1
                elif node != r: node = node.link

    def label(self):
        stack = [(self.root, 0)]
        while stack:
            n, d = stack.pop()
            if not n.ch: n.idx = self.n - d
            stack.extend((c, d + self.length(c)) for c in n.ch.values())

    def find_all(self, p):
        n, i = self.root, 0
        while i < len(p):
            c = n.ch.get(p[i])
            if not c: return []
            j = c.s
            while j <= c.e[0] and i < len(p):
                if self.t[j] != p[i]: return []
                i += 1; j += 1
            n = c
        stack, res = [n], []
        while stack:
            x = stack.pop()
            if not x.ch: res.append(x.idx)
            stack.extend(x.ch.values())
        return sorted(res)

    def longest_repeat(self):
        best, stack = (0, 0), [(self.root, 0)]
        while stack:
            n, d = stack.pop()
            if n.ch and d > best[0] and n != self.root:
                best = d, n.e[0] - d + 1
            stack.extend((c, d + self.length(c)) for c in n.ch.values() if c.ch)
        return self.t[best[1]:best[1] + best[0]]

def naive(text, p):
    return [i for i in range(len(text)-len(p)+1) if text[i:i+len(p)] == p]

if __name__ == "__main__":
    random.seed(3)
    print("SUFFIX TREE (UKKONEN) - DNA SEQUENCE MATCHING")
    print("=" * 62)
    g = "ATGCGATACGCTTGAGGCTATGCGATACG"
    st = SuffixTree(g)
    print("Genome   :", g)
    for p in ["ATGCG", "GATAC", "TTGA", "CCCC"]:
        print(f"Motif {p:<6}-> positions {st.find_all(p)}")
    print("Longest repeated substring:", st.longest_repeat())

    print("\nScalability on synthetic genome (A,C,G,T uniform)")
    print(f"{'Length':>9} | {'Build ms':>9} | {'Query ms (100 motifs)':>21} | {'Naive ms':>9}")
    for L in (10_000, 50_000, 200_000):
        g = "".join(random.choice("ACGT") for _ in range(L))
        t = time.perf_counter(); st = SuffixTree(g); tb = (time.perf_counter()-t)*1000
        m = [g[p:p+12] for p in random.sample(range(L-12), 100)]
        t = time.perf_counter(); r1 = [st.find_all(p) for p in m]; tq = (time.perf_counter()-t)*1000
        t = time.perf_counter(); r2 = [naive(g,p) for p in m]; tn = (time.perf_counter()-t)*1000
        assert r1 == r2
        print(f"{L:>9,} | {tb:>9.1f} | {tq:>21.2f} | {tn:>9.1f}")
    print("All suffix-tree results verified against naive scan.")