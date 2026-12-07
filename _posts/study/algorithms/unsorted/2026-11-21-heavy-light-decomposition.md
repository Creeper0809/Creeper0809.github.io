---
title: "Heavy-Light Decomposition"
permalink: /study/algorithms/unsorted/heavy-light-decomposition/
categories: ["알고리즘"]
tags: ["Heavy-Light Decomposition", "트리"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "트리 경로를 무거운 자식 체인으로 나누고, 두 정점 사이를 배열 구간들로 바꾸는 HLD를 구현한다."
---

트리에서 정점 u부터 v까지의 경로 합을 구한다고 하자. 경로를 직접 걸으면 최악에 정점 n개를 방문한다. Heavy-Light Decomposition(HLD)은 경로를 적은 수의 연속 구간으로 나누어 세그먼트 트리 같은 배열 자료구조로 처리한다.

## 가장 큰 자식을 같은 체인에 넣기

루트를 정하고 각 정점의 서브트리 크기를 계산한다. 자식 중 서브트리가 가장 큰 하나를 heavy child로 고른다. 그 자식으로 가는 간선은 heavy, 나머지는 light로 둔다. 크기가 같으면 하나를 임의로 선택한다.

heavy 간선만 이어서 가면 체인이 생긴다. 정점을 배열에 배치할 때 heavy child를 먼저 방문하면 같은 체인의 정점들이 연속한다.

```text
        0
       / \
      1   2
     / \   \
    3   4   5
```

0의 heavy child를 1, 1의 heavy child를 3으로 고르면 `[0, 1, 3]`이 한 체인이다. `[2, 5]`와 `[4]`는 다른 체인이 된다. 경로 `4 → 1 → 0 → 2 → 5`는 이 세 체인의 구간으로 나눌 수 있다.

## light 간선을 적게 지나는 이유

light child v에는 크기가 v 이상인 heavy sibling이 있다. 따라서 $$size(parent)\ge1+2size(v)$$다. 아래로 light 간선을 지날 때 서브트리 크기가 절반 미만으로 줄어든다. n에서 시작해 1에 도달할 때까지 이런 감소는 $$O(\log n)$$번만 가능하다.

두 정점 경로도 LCA를 기준으로 루트 방향 경로 둘로 나눌 수 있으므로 체인을 $$O(\log n)$$개 지난다. [HLD의 크기 감소 논리](https://cp-algorithms.com/graph/hld.html)가 이 시간 복잡도의 근거다.

## 반복형 전처리

다음 코드는 연결된 무방향 트리와 유효한 루트를 입력받는다고 가정한다. `pos`는 배열 위치, `head`는 체인 맨 위 정점, `end[head]`는 체인의 배열 구간 끝이다.

```python
class HLD:
    def __init__(self, graph, root=0):
        n = len(graph)
        if n == 0 or not 0 <= root < n:
            raise ValueError('nonempty tree and valid root required')
        self.parent = [-1] * n
        self.depth = [0] * n
        self.order = [root]
        for u in self.order:
            for v in graph[u]:
                if v == self.parent[u]:
                    continue
                self.parent[v] = u
                self.depth[v] = self.depth[u] + 1
                self.order.append(v)
        size = [1] * n
        heavy = [-1] * n
        for u in reversed(self.order):
            for v in graph[u]:
                if self.parent[v] != u:
                    continue
                size[u] += size[v]
                if heavy[u] == -1 or size[v] > size[heavy[u]]:
                    heavy[u] = v
        self.heavy = heavy
        self.head = [0] * n
        self.pos = [0] * n
        self.end = [0] * n
        self.vertex = []
        stack = [(root, root)]
        while stack:
            u, head = stack.pop()
            while u != -1:
                self.head[u] = head
                self.pos[u] = len(self.vertex)
                self.vertex.append(u)
                for v in graph[u]:
                    if self.parent[v] == u and v != heavy[u]:
                        stack.append((v, v))
                u = heavy[u]
            self.end[head] = len(self.vertex)

    def path_intervals(self, u, v):
        while self.head[u] != self.head[v]:
            if self.depth[self.head[u]] < self.depth[self.head[v]]:
                u, v = v, u
            yield self.pos[self.head[u]], self.pos[u] + 1
            u = self.parent[self.head[u]]
        left, right = sorted((self.pos[u], self.pos[v]))
        yield left, right + 1
```

## 경로를 끊는 순서

서로 다른 체인에 있다면 head의 깊이가 더 깊은 쪽을 먼저 처리한다. 그 head부터 현재 정점까지는 질의 경로에 포함되므로 배열 구간을 하나 얻고, 현재 정점을 head의 부모로 올린다. 같은 체인에 도달하면 두 정점 사이 구간 하나로 마무리한다.

정점 값을 `base[hld.pos[u]] = value[u]`로 배치하고 위에서 나온 구간마다 합이나 최댓값을 구하면 된다. 전처리는 $$O(n)$$, 각 구간 질의가 $$O(\log n)$$이면 경로 질의는 $$O(\log^2 n)$$이다.

## 정점·간선과 연산 순서

간선 값을 저장할 때는 자식 정점의 위치에 부모 간선 값을 둔다. 마지막 같은 체인의 구간에서 LCA의 위치를 제외해야 경로 밖의 부모 간선이 섞이지 않는다.

위 `path_intervals`는 경로 방향을 보존하지 않는다. 합·최솟값처럼 교환 가능한 연산에는 그대로 쓰지만, 문자열 연결이나 행렬 곱은 u쪽과 v쪽 결과를 따로 모으고 방향을 맞춰 결합해야 한다.

HLD는 트리의 간선 구조가 고정된 상황을 기준으로 한다. 간선을 자르고 다시 잇는 작업까지 필요하면 [Link-Cut Tree](/study/algorithms/unsorted/link-cut-tree-ringkeu-keos-teuri/) 같은 동적 트리 구조를 고려한다.
