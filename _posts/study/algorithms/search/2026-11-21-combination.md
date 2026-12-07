---
title: "Combination"
permalink: /study/algorithms/search/combination/
categories: ["알고리즘"]
tags: ["탐색", "조합"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "조합을 인덱스 증가 순서로 생성하고, 이항계수와 파스칼 점화식으로 경우의 수를 구한다."
---

서로 다른 세 숫자 `1, 2, 3`에서 두 개를 고르면 `(1, 2)`, `(1, 3)`, `(2, 3)`을 얻는다. `(2, 1)`은 이미 고른 `(1, 2)`와 같은 선택이다. **조합은 순서를 구분하지 않고 원소를 고르는 경우**를 센다.

## 같은 선택을 한 번만 만들기

백트래킹으로 원소를 고를 때마다 처음부터 탐색하면 `(1, 2)`와 `(2, 1)`을 모두 만든다. 다음 원소의 인덱스를 이전 인덱스보다 크게 제한하면 이 중복을 없앨 수 있다.

```text
[]
├─ [1] ─ [1, 2], [1, 3]
├─ [2] ─ [2, 3]
└─ [3] ─ 남은 원소가 없어 종료
```

선택한 원소 자체를 정렬할 필요는 없다. 입력 배열이 `[30, 10, 20]`이어도 인덱스가 증가하는 순서로 고르면 각 위치 조합을 한 번씩 방문한다. 다만 입력에 같은 값이 있으면 서로 다른 인덱스에서 같은 값 조합이 나올 수 있다. 그때는 값의 중복도 제거할지 문제 조건을 확인해야 한다.

## 조합 생성 코드

```python
def combinations_of(values, r):
    n = len(values)
    if not 0 <= r <= n:
        return
    chosen = []

    def dfs(start):
        need = r - len(chosen)
        if need == 0:
            yield tuple(chosen)
            return
        # i 뒤에 need - 1개를 더 고를 수 있어야 한다.
        for i in range(start, n - need + 1):
            chosen.append(values[i])
            yield from dfs(i + 1)
            chosen.pop()

    yield from dfs(0)

print(list(combinations_of([1, 2, 3], 2)))
# [(1, 2), (1, 3), (2, 3)]
```

`r = 0`이면 빈 조합 `()` 하나를 만든다. 생성 결과를 전부 출력하는 데는 $$O(r\binom nr)$$ 시간이 필요하고, 결과를 따로 모으지 않으면 재귀와 선택 배열에는 $$O(r)$$ 공간을 쓴다. Python에서는 같은 용도로 `itertools.combinations`를 사용할 수 있다.

## 조합의 개수

서로 다른 n개에서 r개를 순서 있게 뽑으면 $$n(n-1)\cdots(n-r+1)$$가지다. 같은 r개를 나열하는 $$r!$$가지가 하나의 조합에 해당하므로 다음을 얻는다.

$$
\binom nr=\frac{n!}{r!(n-r)!}
$$

예를 들어 5개 중 2개를 고르는 경우는 $$5\times4/2=10$$가지다. 남길 r개를 정하는 것과 제외할 n-r개를 정하는 것은 일대일로 대응하므로 $$\binom nr=\binom n{n-r}$$도 성립한다.

## 파스칼 점화식

마지막 원소를 고르는 경우에는 나머지 n-1개에서 r-1개를 골라야 한다. 고르지 않는 경우에는 나머지 n-1개에서 r개를 고른다.

$$
\binom nr=\binom{n-1}{r-1}+\binom{n-1}r
$$

경계값은 $$\binom n0=\binom nn=1$$이다. 덧셈만 필요하므로 나머지를 구하는 문제에서도 그대로 DP를 만들 수 있다.

```python
def binomial(n, r):
    if not 0 <= r <= n:
        return 0
    r = min(r, n - r)
    dp = [0] * (r + 1)
    dp[0] = 1
    for size in range(1, n + 1):
        for take in range(min(size, r), 0, -1):
            dp[take] += dp[take - 1]
    return dp[r]
```

오른쪽부터 갱신해야 이전 행의 값을 사용한다. 왼쪽부터 갱신하면 같은 단계에서 바뀐 값이 다시 더해진다. 시간은 $$O(nr)$$, 공간은 $$O(r)$$다. 개수만 필요하면 조합을 전부 생성하는 대신 이 점화식이나 `math.comb`를 사용하면 된다.

## 중복 조합

같은 종류를 여러 번 고를 수 있다면 중복 조합이다. n종류에서 r개를 고르는 경우의 수는 $$\binom{n+r-1}r$$이다. 각 종류의 개수를 $$x_i$$라고 두면 $$x_1+\cdots+x_n=r$$인 음이 아닌 정수 해를 세는 문제로 바뀐다. r개의 별 사이에 n-1개의 칸막이를 놓는 것으로 이 식을 얻을 수 있다.
