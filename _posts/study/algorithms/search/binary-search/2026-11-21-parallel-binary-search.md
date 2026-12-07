---
title: "Parallel Binary Search"
permalink: /study/algorithms/search/binary-search/parallel-binary-search/
categories: ["알고리즘"]
tags: ["탐색", "이분 탐색"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "여러 질의의 이분 탐색 중간값을 한 라운드에 모아, 사건을 시간순으로 한 번씩 적용하며 최초 만족 시점을 구한다."
---

시간순으로 사건이 추가되고 각 질문이 ‘조건을 처음 만족하는 시간’을 묻는다고 하자. 질문마다 이분 탐색하면서 매번 과거 사건을 처음부터 재현하면 같은 작업을 반복하게 된다. **Parallel Binary Search는 여러 질문의 중간값을 모아서 한 번의 시간순 순회로 판정한다.**

## 질문마다 다른 답 구간

사건이 T개라면 시간 0은 아무 사건도 적용하지 않은 상태, 시간 t는 앞의 t개 사건을 적용한 상태다. 각 질문에 대해 한 번 참이 되면 이후에도 참인 판정식이 있어야 한다.

세 위치의 값이 모두 0이고 사건이 `(0에 +2)`, `(1에 +3)`, `(0에 +1)`이라고 하자. 구간 `[0, 2)`의 합이 4 이상이 되는 최초 시간은 2이고, 위치 0의 값이 3 이상이 되는 최초 시간은 3이다.

두 질문이 같은 중간 시간 2를 검사한다면 사건 두 개를 한 번만 적용한 뒤 각각 판정하면 된다. 중간 시간이 다르더라도 작은 시간부터 처리하면 상태를 앞으로만 진행시킬 수 있다.

## 한 라운드의 처리

1. 아직 답이 확정되지 않은 질문마다 중간 시간 mid를 계산한다.
2. 같은 mid를 검사하는 질문들을 버킷에 모은다.
3. 자료구조를 초기 상태로 되돌린다.
4. 시간 0의 질문을 검사하고, 사건을 하나씩 적용하면서 해당 시간의 질문을 검사한다.
5. 참인 질문은 답 구간의 오른쪽, 거짓인 질문은 왼쪽 경계를 갱신한다.

이 과정을 답 구간이 한 칸이 될 때까지 반복한다. 이름의 parallel은 여러 탐색을 함께 진행한다는 뜻이며, 멀티스레드를 사용해야 하는 알고리즘은 아니다.

## Fenwick Tree로 구간 합 판정

다음 구현의 사건은 `(위치, 증가량)`, 질문은 `(왼쪽, 오른쪽, 목표 합)`이다. 오른쪽 끝은 포함하지 않는다. 증가량은 음이 아니어야 합의 단조성이 보장된다.

```python
def earliest_threshold(n, events, queries):
    if n <= 0:
        raise ValueError('positive size required')
    if any(not 0 <= p < n or delta < 0 for p, delta in events):
        raise ValueError('events must be valid nonnegative additions')
    if any(not 0 <= l <= r <= n for l, r, _ in queries):
        raise ValueError('invalid query range')
    t = len(events)
    low = [-1] * len(queries)     # artificial false boundary
    high = [t+1] * len(queries)   # sentinel: never satisfied
    while True:
        buckets = [[] for _ in range(t+1)]
        active = False
        for i in range(len(queries)):
            if high[i] - low[i] > 1:
                active = True
                buckets[(low[i]+high[i])//2].append(i)
        if not active:
            break
        bit = [0] * (n+1)

        def add(position, delta):
            position += 1
            while position <= n:
                bit[position] += delta
                position += position & -position

        def prefix(end):
            result = 0
            while end:
                result += bit[end]
                end -= end & -end
            return result

        for time in range(t+1):
            if time:
                add(*events[time-1])
            for i in buckets[time]:
                left, right, target = queries[i]
                if prefix(right) - prefix(left) >= target:
                    high[i] = time
                else:
                    low[i] = time
    return [None if time == t+1 else time for time in high]

assert earliest_threshold(2, [(0,2),(1,3),(0,1)],
                          [(0,2,4),(0,1,3),(0,2,0),(0,2,9)]) == [2,3,0,None]
```

시간 0도 검사하기 때문에 목표가 이미 만족되면 0을 반환한다. 마지막까지 만족되지 않는 질문은 `None`으로 남긴다. 사건이 하나도 없는 경우도 같은 경계 처리로 동작한다.

## 비용이 줄어드는 부분

질문 수가 Q라면 라운드 수는 $$O(\log(T+2))$$다. 한 라운드에서 사건 T개와 질문 Q개를 처리하고 Fenwick Tree 연산 하나는 $$O(\log N)$$이다. 배열 초기화까지 포함하면 전체 시간은 $$O((N+(T+Q)\log N)\log(T+2))$$다.

질문마다 이분 탐색을 따로 할 때 반복되던 사건 재현을 한 라운드에 공유한다. 사건 처리가 DSU의 간선 추가이고 질문이 두 정점의 연결 여부라면 같은 틀에 DSU를 넣을 수도 있다.

## 적용 전 확인할 조건

삭제나 음수 갱신 때문에 판정이 참에서 거짓으로 되돌아가면 이분 탐색을 적용할 수 없다. 각 라운드의 초기화가 너무 비싸거나 상태를 과거로 되돌리는 처리가 쉽다면 rollback·영속 자료구조가 더 적합할 수도 있다. 판정의 단조성과 상태 재현 비용을 따로 확인해야 한다.
