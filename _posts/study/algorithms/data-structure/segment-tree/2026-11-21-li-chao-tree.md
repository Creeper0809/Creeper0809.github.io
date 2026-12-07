---
title: "Li Chao Tree"
permalink: /study/algorithms/data-structure/segment-tree/li-chao-tree/
categories: ["알고리즘"]
tags: ["자료 구조", "세그먼트 트리"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "직선의 중간점 승자를 저장하는 Li Chao Tree를 구현하고, 패배한 직선을 한쪽 자식으로만 내리는 이유를 설명한다."
---

직선 $$2x+3$$과 $$-x+9$$가 있다고 하자. x=0에서는 첫 직선의 값 3이 작고, x=4에서는 두 번째 직선의 값 5가 작다. 어느 직선이 최선인지는 질의 좌표에 따라 바뀐다. Li Chao Tree는 이런 직선들을 추가하면서 특정 x에서의 최솟값을 구한다.

## 중간점에서 이긴 직선 남기기

노드가 담당하는 x구간의 중간점에서 두 직선을 비교한다. 값이 더 작은 직선은 현재 노드에 남긴다. 패배한 직선도 양 끝 중 한쪽에서는 이길 수 있으므로 그쪽 자식으로 보낸다.

예를 들어 좌표가 `[0, 1, 2, 3, 4]`이면 중간점 x=2에서 두 직선의 값은 모두 7이다. 첫 직선을 남겼다고 하면 두 번째 직선은 오른쪽 x=4에서 더 작으므로 오른쪽 자식으로 내려간다.

왜 양쪽으로 내려가지 않아도 될까? 두 직선의 차이는 일차식이라 부호가 많아야 한 번 바뀐다. 중간점에서 진 직선이 왼쪽 끝과 오른쪽 끝에서 모두 이길 수는 없다. 이 성질로 삽입 경로를 하나만 따라간다. [Li Chao Tree의 표준 구성](https://cp-algorithms.com/geometry/convex_hull_trick.html)도 한 구간의 중간점 비교를 사용한다.

## 질의는 경로의 모든 후보 비교

루트의 직선은 루트 중간점에서 유리한 후보이며, 전체 구간의 모든 x에서 가장 좋은 직선이라는 보장은 없다. x가 속한 자식으로 내려가면서 각 노드의 직선값을 계산해 최솟값을 취해야 한다.

직선을 추가할 때 기울기 순서나 질의 좌표의 증가 순서를 요구하지 않는다. 대신 사용할 x의 범위를 정하거나, 아래처럼 질의 좌표 전체를 미리 모아 두어야 한다.

## 질의 좌표를 압축한 구현

좌표는 정렬만 하고 직선값은 원래 좌표로 계산한다. 저장된 좌표 중에서만 질의할 수 있다.

```python
class LiChao:
    def __init__(self, xs):
        self.xs = sorted(set(xs))
        if not self.xs:
            raise ValueError('at least one query coordinate required')
        self.index = {x: i for i, x in enumerate(self.xs)}
        self.lines = [None] * (4 * len(self.xs))

    @staticmethod
    def value(line, x):
        return line[0] * x + line[1]

    def add(self, slope, intercept):
        def insert(node, left, right, line):
            if self.lines[node] is None:
                self.lines[node] = line
                return
            mid = (left + right) // 2
            if self.value(line, self.xs[mid]) < self.value(self.lines[node], self.xs[mid]):
                self.lines[node], line = line, self.lines[node]
            if left == right:
                return
            kept = self.lines[node]
            if self.value(line, self.xs[left]) < self.value(kept, self.xs[left]):
                insert(node*2, left, mid, line)
            elif self.value(line, self.xs[right]) < self.value(kept, self.xs[right]):
                insert(node*2+1, mid+1, right, line)

        insert(1, 0, len(self.xs)-1, (slope, intercept))

    def query(self, x):
        position = self.index[x]
        node, left, right = 1, 0, len(self.xs)-1
        answer = None
        while True:
            line = self.lines[node]
            if line is not None:
                value = self.value(line, x)
                answer = value if answer is None else min(answer, value)
            if left == right:
                return answer  # None means no lines have been inserted.
            mid = (left + right) // 2
            if position <= mid:
                node, right = node*2, mid
            else:
                node, left = node*2+1, mid+1

hull = LiChao([0, 1, 2, 3, 4])
hull.add(2, 3)
hull.add(-1, 9)
assert [hull.query(x) for x in range(5)] == [3, 5, 7, 6, 5]
```

같은 기울기도 별도 교점 계산 없이 처리된다. 절편이 더 큰 직선은 어느 좌표에서도 이길 수 없어 내려가지 않는다. Python 정수는 곱셈 결과를 그대로 표현하지만, C++에서는 기울기와 좌표의 곱에 `__int128` 등이 필요한지 확인해야 한다.

## 복잡도와 CHT 선택

서로 다른 질의 좌표 수가 M이면 전처리 정렬은 $$O(M\log M)$$, 직선 추가와 질의는 각각 $$O(\log M)$$, 배열 공간은 $$O(M)$$이다. 이 구현은 모든 정수 좌표를 저장하지 않으므로 좌표의 절댓값이 커도 높이가 증가하지 않는다.

기울기와 질의가 모두 단조인 문제에서는 [CHT](/study/algorithms/unsorted/bolrog-ggeobjileul-iyonghan-coejeoghwa/)의 덱 구현이 더 빠를 수 있다. 순서가 자유로운 직선 추가에는 Li Chao Tree가 편하다. 직선이 특정 x구간에서만 유효하다면 해당 구간에 제한해 삽입하는 확장이 필요하며, 위 코드는 전체 좌표에서 유효한 직선만 다룬다.
