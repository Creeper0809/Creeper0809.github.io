---
title: "Dynamic Segment Tree"
permalink: /study/algorithms/data-structure/segment-tree/dynamic-segement-tree/
categories: ["알고리즘"]
tags: ["자료 구조", "세그먼트 트리"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "좌표 범위가 클 때 방문한 경로만 만드는 세그먼트 트리를 구현하고, 좌표 압축·영속성과의 차이를 구분한다."
---

좌표가 0부터 $$10^{18}$$까지인데 실제 갱신은 10만 번만 들어온다고 하자. 모든 좌표에 대응하는 배열을 만들 수는 없다. 세그먼트 트리의 구간 분할은 그대로 두고, **실제로 접근한 경로의 노드만 생성**하면 필요한 부분만 저장할 수 있다.

## 없는 노드는 초기 상태

범위 `[0, 15]`에서 좌표 11에 5를 더한다고 하자. 방문하는 구간은 다음과 같다.

```text
[0, 15] → [8, 15] → [8, 11] → [10, 11] → [11, 11]
```

다른 구간은 아직 값이 모두 0이므로 노드를 만들지 않아도 된다. 각 노드는 왼쪽·오른쪽 자식의 인덱스와 구간 합을 저장한다. 존재하지 않는 자식의 합은 0으로 읽는다.

이 구조는 동적 세그먼트 트리 또는 sparse/implicit segment tree라고 부른다. 여기서 동적이라는 말은 필요한 노드를 지연 생성한다는 뜻으로 사용한다. 기존 버전을 보존하는 영속 세그먼트 트리는 별도의 성질이다.

## 점 덧셈과 구간 합

아래 코드는 정수 좌표의 양 끝을 포함하는 구간을 사용한다. 갱신 때만 노드를 만들고 질의에서는 노드를 생성하지 않는다.

```python
class SparseSegmentTree:
    def __init__(self, low, high):
        if low > high:
            raise ValueError('invalid domain')
        self.low, self.high = low, high
        self.nodes = [[-1, -1, 0]]  # left, right, sum

    def add(self, position, delta):
        if not self.low <= position <= self.high:
            raise IndexError(position)

        def visit(node, left, right):
            self.nodes[node][2] += delta
            if left == right:
                return
            mid = (left + right) // 2
            side = 0 if position <= mid else 1
            child = self.nodes[node][side]
            if child == -1:
                child = len(self.nodes)
                self.nodes[node][side] = child
                self.nodes.append([-1, -1, 0])
            if side == 0:
                visit(child, left, mid)
            else:
                visit(child, mid+1, right)

        visit(0, self.low, self.high)

    def query(self, ql, qr):
        def visit(node, left, right):
            if node == -1 or qr < left or right < ql:
                return 0
            if ql <= left and right <= qr:
                return self.nodes[node][2]
            mid = (left + right) // 2
            return (visit(self.nodes[node][0], left, mid)
                    + visit(self.nodes[node][1], mid+1, right))
        return 0 if ql > qr else visit(0, self.low, self.high)

tree = SparseSegmentTree(0, 10**18)
tree.add(11, 5)
tree.add(10**18, 7)
assert tree.query(0, 20) == 5
assert tree.query(0, 10**18) == 12
```

노드 풀이 배열이므로 C++로 옮길 때도 자식 번호를 저장하면 된다. `vector`에 새 노드를 추가하면서 기존 원소의 참조를 계속 잡고 있으면 재할당으로 참조가 무효화될 수 있으므로 주의해야 한다.

## 시간과 공간

좌표 구간의 길이를 U라 하면 높이는 $$O(\log U)$$다. 점 갱신과 구간 합 질의는 각각 $$O(\log U)$$이고, Q번 점 갱신 뒤의 노드 수는 최악에 $$O(Q\log U)$$다. 경로를 공유하므로 실제 생성 수는 이 상한보다 적을 수 있다.

구간 갱신까지 추가하려면 lazy 값을 어떻게 미생성 자식에게 전달할지 설계해야 한다. ‘노드가 없다 = 합이 0’이라는 약속도 초기값이 모두 0일 때만 그대로 사용할 수 있다. 구간 길이에 비례하는 초기값이 있다면 미생성 구간의 값을 따로 계산해야 한다.

## 좌표 압축으로 충분한 경우

모든 갱신 좌표를 미리 알면 정렬해서 압축한 뒤 일반 세그먼트 트리를 쓰는 편이 단순하고 메모리도 작을 수 있다. 온라인으로 처음 보는 좌표가 계속 나오거나 원래 좌표 구간을 직접 나눠야 하는 경우에 동적 구조가 유용하다.

압축은 좌표의 순서를 보존하지만 실제 간격은 바꾼다. 점의 합을 구하는 문제는 순서만으로 충분한 경우가 많고, 길이나 면적을 계산하는 문제는 원래 좌표의 차이도 저장해야 한다.
