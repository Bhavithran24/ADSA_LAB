import bisect, random

class Node:
    def __init__(self, leaf):
        self.leaf, self.keys, self.children, self.next = leaf, [], [], None

class BPlusTree:
    def __init__(self, order=4):
        self.order, self.max_keys = order, order-1
        self.root, self.node_reads = Node(True), 0

    def _leaf(self, key):
        n = self.root
        self.node_reads += 1
        while not n.leaf:
            n = n.children[bisect.bisect_right(n.keys, key)]
            self.node_reads += 1
        return n

    def search(self, key):
        n = self._leaf(key)
        i = bisect.bisect_left(n.keys, key)
        return n.children[i] if i < len(n.keys) and n.keys[i] == key else None

    def range_search(self, lo, hi):
        n, out = self._leaf(lo), []
        while n:
            for k, rid in zip(n.keys, n.children):
                if k > hi: return out
                if k >= lo: out.append((k, rid))
            n = n.next
            if n: self.node_reads += 1
        return out

    def insert(self, key, rid):
        s = self._insert(self.root, key, rid)
        if s:
            sep, r = s
            old = self.root
            self.root = Node(False)
            self.root.keys, self.root.children = [sep], [old, r]

    def _insert(self, n, key, rid):
        if n.leaf:
            i = bisect.bisect_left(n.keys, key)
            if i < len(n.keys) and n.keys[i] == key:
                n.children[i] = rid
                return
            n.keys.insert(i, key)
            n.children.insert(i, rid)
            if len(n.keys) <= self.max_keys: return
            m = len(n.keys)//2
            r = Node(True)
            r.keys, r.children = n.keys[m:], n.children[m:]
            n.keys, n.children = n.keys[:m], n.children[:m]
            r.next, n.next = n.next, r
            return r.keys[0], r

        i = bisect.bisect_right(n.keys, key)
        s = self._insert(n.children[i], key, rid)
        if not s: return
        sep, r = s
        n.keys.insert(i, sep)
        n.children.insert(i+1, r)
        if len(n.keys) <= self.max_keys: return
        m = len(n.keys)//2
        up, r = n.keys[m], Node(False)
        r.keys, r.children = n.keys[m+1:], n.children[m+1:]
        n.keys, n.children = n.keys[:m], n.children[:m+1]
        return up, r

    def delete(self, key):
        n = self._leaf(key)
        i = bisect.bisect_left(n.keys, key)
        if i < len(n.keys) and n.keys[i] == key:
            n.keys.pop(i)
            n.children.pop(i)
            return True
        return False

    def stats(self):
        h, n = 1, self.root
        while not n.leaf:
            h += 1
            n = n.children[0]
        stack, count, leaves = [self.root], 0, 0
        while stack:
            x = stack.pop()
            count += 1
            if x.leaf: leaves += 1
            else: stack.extend(x.children)
        return h, count, leaves

    def print_tree(self):
        level = [self.root]
        while level:
            print("   ", "  ".join(str(n.keys) for n in level))
            level = [] if level[0].leaf else [c for n in level for c in n.children]


if __name__ == "__main__":
    random.seed(7)
    depts = ["CSE", "ECE", "MECH", "CIVIL", "EEE"]
    table = {}
    print("B+ TREE INDEX ON EMPLOYEE(emp_id)")
    print("="*60)

    demo = BPlusTree(4)
    for k in [10,20,5,6,12,30,7,17,3,25,28,40]:
        demo.insert(k, f"RID{k}")
    print("Small tree (order 4) after 12 inserts:")
    demo.print_tree()

    N = 100_000
    ids = random.sample(range(100000,999999), N)
    for rid, eid in enumerate(ids):
        table[rid] = (eid, f"Emp{rid}", random.choice(depts),
                       random.randint(30000,200000))

    print(f"\nBulk table: {N:,} employee records")
    print(f"{'Order':>6} | {'Height':>6} | {'Nodes':>7} | {'Leaves':>7} | {'I/O per lookup':>14}")

    for order in (4,16,64,128):
        t = BPlusTree(order)
        for rid, eid in enumerate(ids): t.insert(eid, rid)
        t.node_reads = 0
        for eid in ids[:1000]:
            assert table[t.search(eid)][0] == eid
        h,c,l = t.stats()
        print(f"{order:>6} | {h:>6} | {c:>7} | {l:>7} | {t.node_reads/1000:>14.1f}")

    t = BPlusTree(64)
    for rid, eid in enumerate(ids): t.insert(eid, rid)

    q = ids[123]
    print(f"\nPoint query emp_id={q}: {table[t.search(q)]}")
    t.node_reads = 0
    res = t.range_search(500000,501000)
    print(f"Range query 500000..501000 -> {len(res)} rows, pages read = {t.node_reads}")
    for k,rid in res[:3]: print("   ", table[rid])
    print(f"Full-scan equivalent would read {N:,} records")
    t.delete(q)
    print("After DELETE emp_id=", q, ": search ->", t.search(q))