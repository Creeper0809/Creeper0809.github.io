---
title: "Permutation"
permalink: /study/algorithms/search/permutation/
categories: ["알고리즘"]
tags: ["탐색", "순열"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "순열의 탐색 상태와 방문 배열을 살펴보고, 중복 원소가 있을 때 같은 결과를 걸러내는 방법을 정리한다."
---

`1, 2, 3` 중 두 개를 골라 줄 세우면 `12, 13, 21, 23, 31, 32`가 나온다. `12`와 `21`은 순서가 다르므로 서로 다른 순열이다. 배치 순서가 결과에 영향을 주는 완전 탐색에서 이 구조를 자주 사용한다.

## 방문 배열로 같은 원소의 재사용 막기

첫 자리를 정한 뒤에는 아직 쓰지 않은 원소로 다음 자리를 채운다. 현재 선택은 `path`, 이미 사용한 위치는 `used`에 저장한다.

```text
[] → [1] → [1, 2], [1, 3]
   → [2] → [2, 1], [2, 3]
   → [3] → [3, 1], [3, 2]
```

재귀가 돌아오면 선택과 방문 표시를 함께 되돌린다. 한쪽만 복구하면 다음 가지의 탐색 상태가 틀어진다.

```python
def permutations_of(values, r):
    n = len(values)
    if not 0 <= r <= n:
        return
    used = [False] * n
    path = []

    def dfs():
        if len(path) == r:
            yield tuple(path)
            return
        for i in range(n):
            if used[i]:
                continue
            used[i] = True
            path.append(values[i])
            yield from dfs()
            path.pop()
            used[i] = False

    yield from dfs()

print(list(permutations_of([1, 2, 3], 2)))
```

원소가 서로 다르면 결과 개수는 $$P(n,r)=n!/(n-r)!$$다. 출력 자체에 $$\Omega(rP(n,r))$$ 시간이 필요하고, 위 코드는 각 재귀 단계에서 n개 위치를 검사하는 비용도 든다. 보조 공간은 방문 배열과 재귀를 합쳐 $$O(n)$$이다. Python의 `itertools.permutations`도 위치를 구분해서 순열을 만든다.

## 같은 값이 들어 있으면

`[1, 1, 2]`의 두 1을 다른 위치로 취급하면 `112`가 두 번 나온다. 값으로 구분한 결과만 필요하다면 배열을 정렬하고, **같은 깊이에서 같은 값을 두 번 고르지 않게** 해야 한다.

```python
def unique_permutations(values):
    values = sorted(values)
    n = len(values)
    used = [False] * n
    path = []

    def dfs():
        if len(path) == n:
            yield tuple(path)
            return
        for i in range(n):
            if used[i]:
                continue
            if i > 0 and values[i] == values[i - 1] and not used[i - 1]:
                continue
            used[i] = True
            path.append(values[i])
            yield from dfs()
            path.pop()
            used[i] = False

    yield from dfs()
```

앞의 같은 값이 아직 사용되지 않았다면 이번 깊이에서는 앞의 위치가 대표로 선택된다. 앞의 같은 값이 이미 경로에 들어 있다면 두 번째 같은 값도 이어서 고를 수 있다. 따라서 `112`를 누락하지 않으면서 중복 결과를 없앤다.

각 값의 개수가 $$c_1,\ldots,c_k$$일 때 서로 다른 전체 순열은 $$n!/(c_1!\cdots c_k!)$$개다. `[1, 1, 2]`는 `112, 121, 211`의 세 가지다.

## 사전순 다음 순열

현재 배열 다음에 오는 순열 하나만 구할 수도 있다.

1. 오른쪽에서 처음으로 `a[i] < a[i+1]`인 위치 i를 찾는다.
2. 오른쪽에서 `a[i]`보다 큰 첫 원소 `a[j]`를 찾고 교환한다.
3. i 뒤의 구간을 뒤집는다.

`[1, 3, 2]`에서는 1이 바꿀 자리이고, 1보다 큰 오른쪽 원소 2와 교환한다. `[2, 3, 1]`의 뒤 구간을 뒤집으면 `[2, 1, 3]`이 된다. 처음부터 끝까지 내림차순이면 마지막 순열이다.

이 과정은 한 번에 $$O(n)$$이며 C++에서는 `std::next_permutation`으로 제공한다. 정렬된 배열부터 시작하면 같은 값이 있는 배열도 서로 다른 값 순열을 순서대로 방문한다.
