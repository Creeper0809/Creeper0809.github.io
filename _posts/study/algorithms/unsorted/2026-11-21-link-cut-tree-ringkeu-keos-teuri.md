---
title: "Link-Cut Tree (링크 컷 트리)"
permalink: /study/algorithms/unsorted/link-cut-tree-ringkeu-keos-teuri/
categories: ["알고리즘"]
tags: ["링크 컷 트리", "트리"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "preferred path를 splay tree로 관리해 간선 연결·삭제와 경로 합을 처리하는 Link-Cut Tree를 설명한다."
---

트리의 두 정점 사이 경로 합을 처리하던 중 간선을 자르고 다른 곳에 연결해야 한다고 하자. 간선 구조가 바뀌면 HLD의 서브트리 크기와 체인을 다시 계산해야 한다. Link-Cut Tree(LCT)는 **포리스트의 구조 변경과 경로 질의**를 함께 처리한다.

## 원래 트리와 보조 트리

LCT에는 두 트리가 겹쳐 있다. 원래 문제의 간선으로 이루어진 represented tree와, 선택한 경로를 저장하는 보조 splay tree다. splay tree의 회전은 경로를 저장하는 모양을 바꿀 뿐 원래 간선을 자르거나 잇는 작업은 아니다.

각 정점에서 자식 하나를 preferred child로 선택하면 preferred path들이 생긴다. 각 경로를 splay tree에 저장하고, 중위 순서가 원래 트리에서 위에서 아래로 가는 경로 순서가 되게 한다. 자주 접근한 경로에 맞춰 preferred child가 바뀐다.

## access가 만드는 경로

`access(x)`는 현재 루트에서 x까지의 경로를 하나의 보조 트리로 드러낸다. x에서 루트 방향으로 올라가며 각 정점을 splay하고, 오른쪽 자식을 방금 처리한 아래쪽 경로로 바꾼다. 마지막에 x를 splay하면 x가 보조 트리 루트이고 그 왼쪽에 원래 루트까지의 경로가 놓인다.

이때 잘라낸 기존 오른쪽 자식은 원래 트리에서 사라지지 않는다. preferred path에서 빠져나가 다른 보조 트리가 될 뿐이다. 그래서 부모 포인터는 보조 트리 부모와 경로 사이 연결 정보를 겸한다.

## makeroot·link·cut

`makeroot(x)`는 access로 드러낸 경로를 뒤집어 원래 트리의 루트를 x로 바꾼다. 경로 전체의 좌우 반전은 lazy reverse 플래그로 처리한다.

- `link(u, v)`: u를 루트로 만들고 두 정점이 다른 트리에 있을 때 u를 v 아래에 연결한다.
- `cut(u, v)`: u를 루트로 만든 뒤 v에 access한다. 두 정점 사이에 간선 하나만 있는지 확인하고 그 연결을 끊는다.
- 경로 질의: u를 루트로 만들고 v에 access하면 u부터 v까지의 값이 v의 보조 트리에 모인다.

`cut`에서 단순히 경로를 드러냈다는 이유로 왼쪽 자식을 지우면 중간 정점이 있는 경로까지 잘못 끊을 수 있다. 실제로 두 정점이 인접하는지 검사해야 한다.

## 경로 합 구현

정점 번호는 1부터 n까지이며 0은 없는 노드를 뜻한다. 모든 공개 메서드에는 이 범위의 정점 번호를 전달한다. 연결되지 않은 두 정점의 경로 합은 오류로 처리한다.

```python
class LinkCutTree:
    def __init__(self, values):
        n = len(values)
        self.left = [0]*(n+1)
        self.right = [0]*(n+1)
        self.parent = [0]*(n+1)
        self.reverse = [False]*(n+1)
        self.value = [0]+list(values)
        self.total = self.value[:]

    def _root(self, x):
        p = self.parent[x]
        return p == 0 or (self.left[p] != x and self.right[p] != x)

    def _pull(self, x):
        self.total[x] = self.total[self.left[x]] + self.value[x] + self.total[self.right[x]]

    def _flip(self, x):
        if x:
            self.left[x], self.right[x] = self.right[x], self.left[x]
            self.reverse[x] ^= True

    def _push(self, x):
        if self.reverse[x]:
            self._flip(self.left[x])
            self._flip(self.right[x])
            self.reverse[x] = False

    def _rotate(self, x):
        p = self.parent[x]
        g = self.parent[p]
        right_child = self.right[p] == x
        middle = self.left[x] if right_child else self.right[x]
        if not self._root(p):
            if self.left[g] == p:
                self.left[g] = x
            else:
                self.right[g] = x
        self.parent[x] = g
        if right_child:
            self.right[p], self.left[x] = middle, p
        else:
            self.left[p], self.right[x] = middle, p
        if middle:
            self.parent[middle] = p
        self.parent[p] = x
        self._pull(p)
        self._pull(x)

    def _splay(self, x):
        ancestors = [x]
        y = x
        while not self._root(y):
            y = self.parent[y]
            ancestors.append(y)
        for y in reversed(ancestors):
            self._push(y)
        while not self._root(x):
            p = self.parent[x]
            g = self.parent[p]
            if not self._root(p):
                same = (self.left[p] == x) == (self.left[g] == p)
                self._rotate(p if same else x)
            self._rotate(x)

    def access(self, x):
        last, y = 0, x
        while y:
            self._splay(y)
            self.right[y] = last
            if last:
                self.parent[last] = y
            self._pull(y)
            last, y = y, self.parent[y]
        self._splay(x)

    def makeroot(self, x):
        self.access(x)
        self._flip(x)

    def findroot(self, x):
        self.access(x)
        self._push(x)
        while self.left[x]:
            x = self.left[x]
            self._push(x)
        self._splay(x)
        return x

    def link(self, u, v):
        self.makeroot(u)
        if self.findroot(v) == u:
            return False
        self.parent[u] = v
        return True

    def cut(self, u, v):
        self.makeroot(u)
        self.access(v)
        if self.left[v] != u or self.right[u] != 0:
            return False
        self.left[v] = 0
        self.parent[u] = 0
        self._pull(v)
        return True

    def set_value(self, x, value):
        self.access(x)
        self.value[x] = value
        self._pull(x)

    def path_sum(self, u, v):
        self.makeroot(u)
        if self.findroot(v) != u:
            raise ValueError('vertices are disconnected')
        self.access(v)
        return self.total[v]

tree = LinkCutTree([2,3,5])
assert tree.link(1,2) and tree.link(2,3)
assert tree.path_sum(1,3) == 10
tree.set_value(2,7)
assert tree.path_sum(1,3) == 14
assert not tree.cut(1,3)
assert tree.cut(2,3)
assert tree.link(1,3)
assert tree.path_sum(2,3) == 14
```

## 보조 트리 루트 판정

부모 번호가 0인지 만으로 splay의 루트를 판단하면 안 된다. 보조 트리의 루트도 원래 경로를 잇는 부모 포인터가 있을 수 있다. `_root`는 부모의 왼쪽·오른쪽 자식에 실제로 자신이 들어 있는지까지 확인한다.

또 회전 전에 조상부터 reverse 플래그를 내려야 좌우 관계가 맞는다. 합은 경로를 뒤집어도 같지만, 순서에 민감한 연산이면 정방향·역방향 집계값을 함께 저장하고 반전 시 교환해야 한다.

## 상각 복잡도와 범위

Link-Cut Tree의 기본 연산은 splay 분석을 통해 상각 $$O(\log n)$$으로 처리한다. 한 번의 연산이 항상 로그 시간에 끝난다는 최악 시간 보장은 아니다. 동적 트리의 원래 구성과 분석은 [Sleator–Tarjan의 논문](https://www.cs.cmu.edu/~sleator/papers/dynamic-trees.pdf)에서 볼 수 있다.

위 코드는 정점 값의 경로 합만 지원한다. 서브트리 합에는 preferred path 밖의 virtual child 기여도 따로 관리해야 한다. 일반 그래프에서 사이클을 포함한 간선 전체를 그대로 link할 수도 없다. LCT는 포리스트를 유지하고, 사이클을 만드는 link는 거부한다.
