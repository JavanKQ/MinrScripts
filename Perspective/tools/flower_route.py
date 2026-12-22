from collections import deque
import sys
base = """B R B O W B P P P
G X X X B P R Y R
B Y X P Y O O O R
G P O Y R O Y O G
Y R O G G B O Y B
Y B P B X Y P P R
G Y W O R B P Y O
B P B Y R P R X B
O W B W O W B B P"""
fills = {(1,1):'B',(1,2):'O',(1,3):'Y',(2,2):'R',(5,4):'P',(7,7):'Y'}
ring = "ROYGBP"
def ok(a,b):
    if 'X' in (a,b): return False
    if a==b or 'W' in (a,b): return True
    return abs(ring.index(a)-ring.index(b)) in (1,5)
def solve(g, start=(8,4), end=(0,4)):
    prev={start:None}; q=deque([start])
    while q:
        c=q.popleft()
        if c==end: break
        r,k=c
        for dr,dk in ((-1,0),(1,0),(0,-1),(0,1)):
            n=(r+dr,k+dk)
            if 0<=n[0]<9 and 0<=n[1]<9 and n not in prev and ok(g[r][k],g[n[0]][n[1]]):
                prev[n]=c; q.append(n)
    if end not in prev: return None
    p=[end]
    while prev[p[-1]]: p.append(prev[p[-1]])
    return p[::-1]
def count_shortest(g,start=(8,4),end=(0,4)):
    dist={start:0}; cnt={start:1}; q=deque([start])
    while q:
        c=q.popleft(); r,k=c
        for dr,dk in ((-1,0),(1,0),(0,-1),(0,1)):
            n=(r+dr,k+dk)
            if 0<=n[0]<9 and 0<=n[1]<9 and ok(g[r][k],g[n[0]][n[1]]):
                if n not in dist: dist[n]=dist[c]+1; cnt[n]=cnt[c]; q.append(n)
                elif dist[n]==dist[c]+1: cnt[n]+=cnt[c]
    return dist.get(end), cnt.get(end)
g=[row.split() for row in base.splitlines()]
print('without fills:', solve(g))
for (r,k),v in fills.items(): g[r][k]=v
for row in g: print(' '.join(row))
p=solve(g)
print('with fills:', len(p), p)
print(' '.join(g[r][k] for r,k in p))
print('length, number of shortest routes:', count_shortest(g))
