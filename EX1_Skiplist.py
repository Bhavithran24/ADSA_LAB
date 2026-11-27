import random, time, sys
sys.setrecursionlimit(10000)

# Skip List
class SLNode:
    def __init__(self, k, v, l):
        self.key, self.val, self.fwd = k, v, [None]*(l+1)

class SkipList:
    def __init__(self, M=20, p=.5):
        self.MAX, self.p, self.level = M, p, 0
        self.head, self.size, self.cmp = SLNode(None, None, M), 0, 0

    def randlevel(self):
        l = 0
        while random.random() < self.p and l < self.MAX: l += 1
        return l

    def find(self, k):
        u, x = [None]*(self.MAX+1), self.head
        for i in range(self.level, -1, -1):
            while x.fwd[i] and x.fwd[i].key < k:
                self.cmp += 1; x = x.fwd[i]
            self.cmp += 1; u[i] = x
        return u, x.fwd[0]

    def insert(self, k, v):
        u, x = self.find(k)
        if x and x.key == k: x.val = v; return
        l = self.randlevel()
        if l > self.level:
            for i in range(self.level+1, l+1): u[i] = self.head
            self.level = l
        n = SLNode(k, v, l)
        for i in range(l+1): n.fwd[i], u[i].fwd[i] = u[i].fwd[i], n
        self.size += 1

    def search(self, k):
        x = self.head
        for i in range(self.level, -1, -1):
            while x.fwd[i] and x.fwd[i].key < k:
                self.cmp += 1; x = x.fwd[i]
            self.cmp += 1
        x = x.fwd[0]
        return x.val if x and x.key == k else None

    def delete(self, k):
        u, x = self.find(k)
        if not x or x.key != k: return False
        for i in range(self.level+1):
            if u[i].fwd[i] is not x: break
            u[i].fwd[i] = x.fwd[i]
        while self.level and not self.head.fwd[self.level]: self.level -= 1
        self.size -= 1
        return True

    def range_query(self, lo, hi):
        x = self.head
        for i in range(self.level, -1, -1):
            while x.fwd[i] and x.fwd[i].key < lo: x = x.fwd[i]
        x, out = x.fwd[0], []
        while x and x.key <= hi: out.append(x.key); x = x.fwd[0]
        return out

# AVL Tree
class Node:
    def __init__(self, k, v):
        self.key, self.val, self.left, self.right, self.h = k, v, None, None, 1

def h(n): return n.h if n else 0
def update(n): n.h = 1 + max(h(n.left), h(n.right))
def balance(n): return h(n.left)-h(n.right)

def right(n):
    y = n.left; n.left = y.right; y.right = n; update(n); update(y); return y

def left(n):
    y = n.right; n.right = y.left; y.left = n; update(n); update(y); return y

def fix(n):
    update(n); b = balance(n)
    if b > 1:
        if balance(n.left) < 0: n.left = left(n.left)
        return right(n)
    if b < -1:
        if balance(n.right) > 0: n.right = right(n.right)
        return left(n)
    return n

class AVL:
    def __init__(self): self.root, self.cmp = None, 0

    def insert(self, k, v): self.root = self.ins(self.root, k, v)

    def ins(self, n, k, v):
        if not n: return Node(k, v)
        self.cmp += 1
        if k < n.key: n.left = self.ins(n.left, k, v)
        elif k > n.key: n.right = self.ins(n.right, k, v)
        else: n.val = v; return n
        return fix(n)

    def search(self, k):
        n = self.root
        while n:
            self.cmp += 1
            if k == n.key: return n.val
            n = n.left if k < n.key else n.right
        return None

    def delete(self, k): self.root = self.rem(self.root, k)

    def rem(self, n, k):
        if not n: return None
        self.cmp += 1
        if k < n.key: n.left = self.rem(n.left, k)
        elif k > n.key: n.right = self.rem(n.right, k)
        else:
            if not n.left or not n.right: return n.left or n.right
            s = n.right
            while s.left: s = s.left
            n.key, n.val = s.key, s.val
            n.right = self.rem(n.right, s.key)
        return fix(n)

def timeit(fn, keys):
    t = time.perf_counter()
    for k in keys: fn(k)
    return (time.perf_counter()-t)*1000

if __name__ == "__main__":
    random.seed(42)
    print("SKIP LIST vs AVL TREE - ordered index benchmark")
    print("="*74)
    print(f"{'N':>7} | {'Op':<7} | {'SkipList ms':>11} | {'AVL ms':>9} | {'SL cmp/op':>9} | {'AVL cmp/op':>10}")
    print("-"*74)

    for N in (10000, 50000, 100000):
        keys = random.sample(range(1, 10*N), N)
        probe = random.sample(keys, N//2)
        sl, avl = SkipList(), AVL()

        for op, sf, af, data in (
            ("insert", lambda k: sl.insert(k,k), lambda k: avl.insert(k,k), keys),
            ("search", sl.search, avl.search, probe),
            ("delete", sl.delete, avl.delete, probe)):
            sl.cmp = avl.cmp = 0
            ts, ta = timeit(sf,data), timeit(af,data)
            print(f"{N:>7} | {op:<7} | {ts:>11.1f} | {ta:>9.1f} | {sl.cmp/len(data):>9.1f} | {avl.cmp/len(data):>10.1f}")
        print("-"*74)

    sl = SkipList()
    for k in random.sample(range(1,1000),200): sl.insert(k,k)
    print("Skip list levels used :", sl.level+1)
    print("Range query [100,160] :", sl.range_query(100,160))