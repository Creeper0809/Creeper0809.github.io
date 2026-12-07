---
title: "2D Segment Tree"
permalink: /study/algorithms/data-structure/segment-tree/2d-segment-tree/
categories: ["알고리즘"]
tags: ["자료 구조", "세그먼트 트리"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "행 구간마다 열 세그먼트 트리를 두어 직사각형 합과 점 대입을 처리하는 2차원 세그먼트 트리를 구현한다."
---

격자의 한 칸을 바꾸면서 직사각형 안의 합을 계속 구한다고 하자. 값이 고정되어 있으면 2차원 누적합으로 충분하지만, 점 갱신이 들어오면 넓은 범위의 누적합을 다시 바꿔야 한다. 2D Segment Tree는 두 축의 구간을 각각 나누어 갱신과 질의를 처리한다.

## 행 구간 안에 열 구간 저장하기

바깥 트리는 행 구간을 담당한다. 각 행 구간 노드에는 그 행들에 대한 열별 합을 관리하는 안쪽 트리가 있다.

예를 들어 4×4 격자에서 바깥 노드가 행 `[0, 2)`를 담당하면, 그 안쪽 트리의 열 `[1, 3)` 값은 행 0·1과 열 1·2로 이루어진 네 칸의 합이다. 모든 구간은 여기서 반열린 구간 `[시작, 끝)`으로 사용한다.

직사각형 질의는 먼저 행 범위를 $$O(\log N)$$개의 노드로 나누고, 각 노드에서 열 범위를 질의한다. 점 하나를 바꾸면 그 행을 포함하는 조상들에서 해당 열의 값을 갱신한다.

## 3×3 예제

```text
1 2 3
4 5 6
7 8 9
```

행 `[0, 2)`, 열 `[1, 3)`의 합은 `2+3+5+6=16`이다. 중앙의 5를 10으로 바꾸면 같은 질의는 21이 된다. 다른 칸을 모두 다시 계산할 필요 없이 두 축의 조상 경로만 고친다.

## 반복형 구현

아래 구현은 점에 값을 더하는 대신 새 값을 **대입**한다. 직사각형의 양 축 끝은 포함하지 않는다.

```python
class SegmentTree2D:
    def __init__(self, grid):
        if not grid or not grid[0]:
            raise ValueError('nonempty rectangular grid required')
        self.n, self.m = len(grid), len(grid[0])
        if any(len(row) != self.m for row in grid):
            raise ValueError('ragged grid')
        n, m = self.n, self.m
        self.t = [[0] * (2*m) for _ in range(2*n)]
        for i in range(n):
            self.t[n+i][m:2*m] = grid[i][:]
            for j in range(m-1, 0, -1):
                self.t[n+i][j] = self.t[n+i][2*j] + self.t[n+i][2*j+1]
        for i in range(n-1, 0, -1):
            for j in range(1, 2*m):
                self.t[i][j] = self.t[2*i][j] + self.t[2*i+1][j]

    def set(self, row, col, value):
        if not (0 <= row < self.n and 0 <= col < self.m):
            raise IndexError((row, col))
        i, j = row+self.n, col+self.m
        self.t[i][j] = value
        k = j // 2
        while k:
            self.t[i][k] = self.t[i][2*k] + self.t[i][2*k+1]
            k //= 2
        i //= 2
        while i:
            self.t[i][j] = self.t[2*i][j] + self.t[2*i+1][j]
            k = j // 2
            while k:
                self.t[i][k] = self.t[i][2*k] + self.t[i][2*k+1]
                k //= 2
            i //= 2

    def query(self, r1, r2, c1, c2):
        if not (0 <= r1 <= r2 <= self.n and 0 <= c1 <= c2 <= self.m):
            raise IndexError('rectangle outside grid')
        def columns(row):
            left, right, total = c1+self.m, c2+self.m, 0
            while left < right:
                if left & 1:
                    total += self.t[row][left]
                    left += 1
                if right & 1:
                    right -= 1
                    total += self.t[row][right]
                left //= 2
                right //= 2
            return total
        left, right, answer = r1+self.n, r2+self.n, 0
        while left < right:
            if left & 1:
                answer += columns(left)
                left += 1
            if right & 1:
                right -= 1
                answer += columns(right)
            left //= 2
            right //= 2
        return answer

tree = SegmentTree2D([[1,2,3], [4,5,6], [7,8,9]])
assert tree.query(0, 2, 1, 3) == 16
tree.set(1, 1, 10)
assert tree.query(0, 2, 1, 3) == 21
```

## 메모리부터 계산하기

갱신과 질의는 $$O(\log N\log M)$$이다. 위의 반복형 배열은 약 4NM개의 값을 저장하고 초기 구축은 $$O(NM)$$이다. Python에서는 정수와 리스트의 객체 비용이 추가되므로 격자가 커지면 메모리가 빠르게 늘어난다.

좌표 범위만 크고 실제 점이 드문 문제에 이 배열을 그대로 만들면 안 된다. 오프라인 좌표 압축, 행 노드별 열 좌표 압축, 동적 노드 생성 같은 별도 설계를 고려해야 한다.

## 다른 구조와 비교

값이 바뀌지 않는 직사각형 합은 2차원 누적합이 $$O(1)$$ 질의를 제공한다. 점 덧셈과 직사각형 합만 필요하면 2차원 Fenwick Tree가 더 간단하고 메모리도 작을 수 있다. 구간 최솟값처럼 역연산이 없는 결합 연산에는 세그먼트 트리의 장점이 있다.

이 글의 코드는 점 갱신만 지원한다. 직사각형 전체에 값을 더하는 갱신은 두 축에 lazy 값을 둔다고 자동으로 해결되지 않으므로 별도의 자료구조 설계가 필요하다.
