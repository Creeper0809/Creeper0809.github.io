---
title: "Dynamic Tree DP"
permalink: /study/algorithms/unsorted/dynamic-tree-dp/
categories: ["알고리즘"]
tags: ["동적 트리 DP", "트리", "동적 계획법"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "가중치가 바뀌는 트리 최대 독립 집합을 예제로, DP 전이를 max-plus 행렬로 바꾸고 HLD로 변경을 전파한다."
---

트리의 각 정점에 가중치가 있고, 인접한 두 정점을 동시에 고르지 않으면서 가중치 합을 최대화한다고 하자. 한 번만 풀면 트리 DP로 충분하다. 그런데 정점 하나의 가중치가 바뀔 때마다 답을 다시 구해야 하면 매번 전체 트리를 계산하는 데 $$O(n)$$이 든다.

이 글에서는 **간선 구조가 고정된 트리에서 가중치만 바뀌는 최대 독립 집합**을 다룬다. 전이를 작은 행렬로 표현하고 HLD의 체인 단위로 갱신하면 전체 재계산을 피할 수 있다.

## 선택 여부 두 상태

u를 고르지 않을 때의 서브트리 최댓값을 $$f_0(u)$$, 고를 때를 $$f_1(u)$$라 두자.

$$
f_0(u)=\sum_{v\text{ child of }u}\max(f_0(v),f_1(v)),\qquad
f_1(u)=w_u+\sum_{v\text{ child of }u}f_0(v)
$$

u를 고르면 자식은 고를 수 없어 f₀만 더한다. 빈 집합도 허용하므로 가중치가 모두 음수면 정답은 0이다.

## heavy child 하나를 분리

[HLD](/study/algorithms/unsorted/heavy-light-decomposition/)로 heavy child h를 정한다. light child들의 기여만 먼저 합쳐 다음 값을 저장한다.

$$
g_0(u)=\sum_{v\text{ light}}\max(f_0(v),f_1(v)),\qquad
g_1(u)=w_u+\sum_{v\text{ light}}f_0(v)
$$

이제 남은 전이는 $$f_0(u)=g_0(u)+\max(f_0(h),f_1(h))$$, $$f_1(u)=g_1(u)+f_0(h)$$다. heavy child 상태에 대한 작은 함수 하나로 바뀌었다.

## max-plus 행렬

일반 행렬 곱의 합을 최댓값으로, 곱을 덧셈으로 바꾼 max-plus 연산을 사용한다. 불가능한 전이는 $$-\infty$$로 둔다.

$$
\begin{pmatrix}f_0(u)\\f_1(u)\end{pmatrix}
=
\begin{pmatrix}g_0(u)&g_0(u)\\g_1(u)&-\infty\end{pmatrix}
\otimes
\begin{pmatrix}f_0(h)\\f_1(h)\end{pmatrix}
$$

체인의 위에서 아래 순서로 행렬을 곱하면 체인 전체의 전이가 된다. 맨 아래에는 가상의 빈 자식 상태 `(0, 0)`을 넣는다. 결과 행렬의 각 행 최댓값이 체인 head의 f₀, f₁이다.

## 세 정점 예제

루트 0의 가중치는 5이고, heavy child 1의 가중치는 4, light child 2의 가중치는 3이라고 하자. light child의 상태는 `(0, 3)`이므로 루트의 g는 `(3, 5)`다.

$$
M_0=\begin{pmatrix}3&3\\5&-\infty\end{pmatrix},\qquad
M_1=\begin{pmatrix}0&0\\4&-\infty\end{pmatrix}
$$

곱은 $$\begin{pmatrix}7&3\\5&5\end{pmatrix}$$이고, `(0, 0)`에 적용하면 루트 상태 `(7, 5)`를 얻는다. 두 자식만 고르는 값 7이 정답이다. 1의 가중치를 10으로 바꾸면 1의 행렬만 바뀌고 루트 상태는 `(13, 5)`가 된다.

## 체인을 건너가는 변경

u의 가중치가 바뀌면 u의 g₁과 행렬을 갱신한다. 같은 체인의 영향은 세그먼트 트리 행렬 곱이 계산한다. 그 결과 head의 상태가 `(old0, old1)`에서 `(new0, new1)`로 바뀌었다면 head의 부모 p에서 다음만 수정한다.

$$
\begin{aligned}
g_0(p)&\mathrel{+}=\max(new0,new1)-\max(old0,old1)\\
g_1(p)&\mathrel{+}=new0-old0
\end{aligned}
$$

head는 p의 light child이기 때문이다. 이제 p가 속한 체인에서 같은 일을 반복한다. light 간선은 루트까지 $$O(\log n)$$개이므로 체인당 $$O(\log n)$$ 행렬 질의를 쓰면 갱신은 $$O(\log^2 n)$$이다.

## 행렬 곱 세그먼트 트리

행렬 곱은 교환법칙이 성립하지 않으므로 왼쪽 결과와 오른쪽 결과를 구분해 쌓는다. 아래 코드는 앞의 HLD 글에 있는 `HLD` 클래스와 함께 사용한다.

```python
NEG = float('-inf')
IDENTITY = ((0, NEG), (NEG, 0))

def maxplus(a, b):
    return tuple(tuple(max(a[i][0]+b[0][j], a[i][1]+b[1][j])
                       for j in range(2)) for i in range(2))

class MatrixSegmentTree:
    def __init__(self, values):
        self.n = len(values)
        self.t = [IDENTITY] * self.n + values[:]
        for i in range(self.n-1, 0, -1):
            self.t[i] = maxplus(self.t[2*i], self.t[2*i+1])

    def set(self, index, value):
        index += self.n
        self.t[index] = value
        while index > 1:
            index //= 2
            self.t[index] = maxplus(self.t[2*index], self.t[2*index+1])

    def product(self, left, right):
        a = b = IDENTITY
        left += self.n
        right += self.n
        while left < right:
            if left & 1:
                a = maxplus(a, self.t[left])
                left += 1
            if right & 1:
                right -= 1
                b = maxplus(self.t[right], b)
            left //= 2
            right //= 2
        return maxplus(a, b)

class DynamicIndependentSet:
    def __init__(self, graph, weights):
        self.hld = h = HLD(graph)
        self.weights = weights[:]
        n = len(graph)
        f0, f1 = [0]*n, [0]*n
        self.g0, self.g1 = [0]*n, weights[:]
        for u in reversed(h.order):
            f1[u] = weights[u]
            for v in graph[u]:
                if h.parent[v] != u:
                    continue
                f0[u] += max(f0[v], f1[v])
                f1[u] += f0[v]
                if v != h.heavy[u]:
                    self.g0[u] += max(f0[v], f1[v])
                    self.g1[u] += f0[v]
        values = [IDENTITY] * n
        for u in range(n):
            values[h.pos[u]] = self._matrix(u)
        self.seg = MatrixSegmentTree(values)

    def _matrix(self, u):
        return ((self.g0[u], self.g0[u]), (self.g1[u], NEG))

    def _state(self, head):
        h = self.hld
        matrix = self.seg.product(h.pos[head], h.end[head])
        return max(matrix[0]), max(matrix[1])

    def set_weight(self, u, weight):
        self.g1[u] += weight - self.weights[u]
        self.weights[u] = weight
        h = self.hld
        while u != -1:
            head = h.head[u]
            old0, old1 = self._state(head)
            self.seg.set(h.pos[u], self._matrix(u))
            new0, new1 = self._state(head)
            u = h.parent[head]
            if u != -1:
                self.g0[u] += max(new0,new1) - max(old0,old1)
                self.g1[u] += new0-old0
        return self.answer()

    def answer(self):
        return max(self._state(0))

tree = DynamicIndependentSet([[1,2], [0], [0]], [5,4,3])
assert tree.answer() == 7
assert tree.set_weight(1, 10) == 13
```

전처리 시간과 공간은 $$O(n)$$이다. 이 구현의 `answer()`는 루트 체인의 행렬 곱을 질의하므로 $$O(\log n)$$이고, 가중치 갱신은 $$O(\log^2 n)$$이다. 답을 별도로 저장하면 갱신 사이의 읽기는 $$O(1)$$로 만들 수 있다.

모든 트리 DP가 이 방식으로 바뀌는 것은 아니다. 작은 크기의 상태 전이를 결합할 수 있어야 하고, light child의 기여를 바뀐 값만큼 고칠 수 있어야 한다. 간선 자체가 변경되는 경우에는 HLD의 전처리가 유지되지 않으므로 별도 동적 트리 설계가 필요하다.
