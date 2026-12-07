---
title: "Kinetic Segment Tree"
permalink: /study/algorithms/data-structure/segment-tree/kinetic-segment-tree/
categories: ["알고리즘"]
tags: ["자료 구조", "세그먼트 트리"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "시간에 따라 값이 변하는 후보의 승자와 다음 교체 시점을 저장하고, 정수 시간의 kinetic tournament를 구현한다."
---

세 후보의 값이 시간 t에 따라 $$f_0(t)=2t+1$$, $$f_1(t)=-t+10$$, $$f_2(t)=5$$로 변한다고 하자. t=0에서는 0번이 최솟값이고, t=3에서는 2번, t=6에서는 1번이 최솟값이다. 값이 계속 변해도 **현재 승자가 바뀌기 전까지는 같은 비교 결과를 재사용**할 수 있다.

## 토너먼트의 승자와 유효 기한

리프에 후보를 하나씩 놓고 각 내부 노드에는 두 자식 승자 중 값이 작은 후보를 저장한다. 이 토너먼트를 세그먼트 트리 모양으로 만들면 루트가 전체 최솟값 후보를 갖는다.

현재 승자가 앞으로도 이긴다는 부등식을 certificate라고 부른다. 두 직선의 교점으로 이 부등식이 깨지는 시간을 계산할 수 있다. 노드는 승자와 함께 다음 세 시점 중 가장 빠른 것을 저장한다.

- 왼쪽 자식의 승자 관계가 바뀔 수 있는 시점.
- 오른쪽 자식의 승자 관계가 바뀔 수 있는 시점.
- 현재 두 자식 승자의 우열이 바뀌는 시점.

자식 내부에서 후보가 바뀌면 부모가 비교해야 할 직선도 달라지므로 자식의 유효 기한까지 포함해야 한다. 이 방식은 [kinetic tournament 강의 노트](https://jeffe.cs.illinois.edu/teaching/datastructures/2006/notes/11-kineticds.pdf)에서 다루는 certificate 관리의 한 형태다.

## 정수 시간에서 다음 교체 시점

현재 승자 w와 패자 l의 값 차이를 $$d=f_l(t)-f_w(t)\ge0$$이라 하자. 패자의 기울기가 더 작을 때만 미래에 역전할 수 있다. 감소 속도 $$r=a_w-a_l>0$$이면 dt 이후의 차이는 d-r·dt다.

동률일 때 번호가 작은 후보를 선택한다고 하자. 패자 번호가 더 크면 차이가 음수가 되어야 이기므로 $$dt=\lfloor d/r\rfloor+1$$이다. 패자 번호가 더 작으면 차이가 0이 되는 때부터 이기므로 $$dt=\lceil d/r\rceil$$다.

예를 들어 0번 `2t+1`과 1번 `-t+10`은 t=3에서 같다. 번호가 작은 0번이 동률에서 이기므로 1번으로 바뀌는 첫 정수 시간은 4다.

## 고정된 직선들의 정수 시간 구현

다음 코드는 직선 집합이 고정되고 시간이 음이 아닌 정수로 앞으로만 흐르는 경우다. 유효 기한이 지나지 않은 노드는 방문하지 않고, 지난 노드는 자식부터 새 시간에 맞춰 다시 비교한다.

```python
class KineticMinimum:
    def __init__(self, lines):
        if not lines:
            raise ValueError('nonempty lines required')
        self.lines = list(lines)
        self.n = len(lines)
        self.winner = [-1] * (4*self.n)
        self.expiry = [float('inf')] * (4*self.n)
        self.time = 0
        def build(node, left, right):
            if left == right:
                self.winner[node] = left
                return
            mid = (left+right)//2
            build(node*2, left, mid)
            build(node*2+1, mid+1, right)
            self._pull(node, 0)
        build(1, 0, self.n-1)

    def _value(self, index, time):
        a, b = self.lines[index]
        return a*time+b

    def _pull(self, node, time):
        x, y = self.winner[node*2], self.winner[node*2+1]
        if (self._value(x,time), x) > (self._value(y,time), y):
            x, y = y, x
        self.winner[node] = x
        crossing = float('inf')
        rate = self.lines[x][0] - self.lines[y][0]
        if rate > 0:
            difference = self._value(y,time) - self._value(x,time)
            dt = ((difference+rate-1)//rate if y < x
                  else difference//rate+1)
            crossing = time + max(1, dt)
        self.expiry[node] = min(crossing, self.expiry[node*2],
                                self.expiry[node*2+1])

    def minimum_at(self, time):
        if not isinstance(time, int) or time < self.time:
            raise ValueError('integer time must not decrease')
        def refresh(node, left, right):
            if left == right or self.expiry[node] > time:
                return
            mid = (left+right)//2
            refresh(node*2, left, mid)
            refresh(node*2+1, mid+1, right)
            self._pull(node, time)
        refresh(1, 0, self.n-1)
        self.time = time
        index = self.winner[1]
        return index, self._value(index, time)

tree = KineticMinimum([(2,1), (-1,10), (0,5)])
assert tree.minimum_at(0) == (0,1)
assert tree.minimum_at(3) == (2,5)
assert tree.minimum_at(6) == (1,4)
```

시간을 크게 건너뛰면 그 사이의 모든 교체를 출력하지 않고 도착 시점의 승자를 다시 계산한다. 따라서 이 코드는 ‘시간별 최솟값 질의’를 위한 구현이다. 모든 실제 교체 시각을 기록하려면 가장 빠른 이벤트부터 처리하는 별도 루프가 필요하다.

## 이벤트 수와 복잡도

초기 구축과 공간은 $$O(n)$$이다. 다음 유효 기한 이전의 질의는 루트만 확인한다. 한 번에 많은 내부 노드의 유효 기한이 지나면 위 구현의 한 질의는 최악에 $$O(n)$$까지 방문할 수 있다. 전체 비용은 질의 수뿐 아니라 실제로 만료되어 재계산한 노드 수에 달려 있다.

‘세그먼트 트리니까 매 질의가 무조건 $$O(\log n)$$’이라고 볼 수는 없다. 함수가 여러 번 교차하거나 기울기를 계속 바꾸는 갱신이 있으면 이벤트 수 분석도 달라진다. 여기서는 고정된 일차함수와 단조로운 정수 시간에 범위를 한정했다.

## Li Chao Tree와의 차이

Li Chao Tree는 x의 구간을 나눠 직선을 저장한다. 여기서는 후보 번호를 리프에 놓고 시간에 따른 비교 결과의 유효 기한을 관리한다. 시간 순서 없이 임의의 x에서 직선 최솟값만 구하려면 [Li Chao Tree](/study/algorithms/data-structure/segment-tree/li-chao-tree/)가 더 직접적이다. 값의 변화에 맞춰 토너먼트 상태를 유지해야 할 때 kinetic 구조를 고려한다.
