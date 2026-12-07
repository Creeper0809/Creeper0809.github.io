---
title: "Aliens Trick"
permalink: /study/algorithms/unsorted/aliens-trick/
categories: ["알고리즘"]
tags: ["동적 계획법", "Aliens Trick"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "선택 횟수에 벌점을 주어 DP 차원을 줄이고, 횟수의 단조성과 볼록성 조건을 구분해 정답을 복원한다."
---

구간을 정확히 K개 골라 비용을 최소화하는 DP는 보통 `dp[i][k]`처럼 위치와 개수를 함께 저장한다. 개수 차원 때문에 느리다면, 구간을 하나 만들 때마다 벌점 λ를 내도록 바꾸는 방법을 생각할 수 있다. 이 라그랑주 완화 기법을 알고리즘 문제에서 Aliens Trick이라고 부른다.

## 개수 대신 벌점 지불하기

정확히 k개를 사용할 때의 최솟값을 F(k)라 하자. 벌점을 넣은 문제는 다음 값을 구한다.

$$
G(\lambda)=\min_k\bigl(F(k)+\lambda k\bigr)
$$

원래 DP에서 새 구간을 만드는 전이에 λ를 더하면, 개수별 상태를 저장하지 않고도 벌점을 포함한 최솟값을 계산할 수 있는 경우가 있다. 단, 사용 개수는 답 복원과 이분 탐색을 위해 최적값 옆에 같이 기록한다.

예를 들어 $$F(1)=16,F(2)=8,F(3)=6,F(4)=4$$라 하자.

| λ | k=1 | k=2 | k=3 | k=4 | 선택 개수 |
|---:|---:|---:|---:|---:|---|
| 0 | 16 | 8 | 6 | 4 | 4 |
| 2 | 18 | 12 | 12 | 12 | 2·3·4 동률 |
| 3 | 19 | 14 | 15 | 16 | 2 |
| 9 | 25 | 26 | 33 | 40 | 1 |

벌점이 커질수록 많은 개수를 사용하는 해가 불리해진다.

## 선택 개수의 단조성

$$\lambda_1<\lambda_2$$에서 각각 최적 개수를 $$k_1,k_2$$라고 하자. 최적성으로 다음 두 식을 얻는다.

$$
\begin{aligned}
F(k_1)+\lambda_1k_1&\le F(k_2)+\lambda_1k_2\\
F(k_2)+\lambda_2k_2&\le F(k_1)+\lambda_2k_1
\end{aligned}
$$

더해서 정리하면 $$(\lambda_2-\lambda_1)(k_2-k_1)\le0$$이므로 $$k_2\le k_1$$이다. 이 단조성 때문에 벌점에 대한 이분 탐색을 할 수 있다.

## 개수가 K를 건너뛰는 경우

위 표에서 동률일 때 더 적은 개수를 선택하면 선택 개수가 4에서 2로 바뀌며 3을 건너뛴다. λ=2에서는 k=3도 같은 최적 직선에 놓이므로 $$G(2)-2\cdot3=6$$으로 F(3)을 복원할 수 있다.

하지만 이런 복원이 모든 F에 성립하지는 않는다. $$F(1)=0,F(2)=100,F(3)=0$$이면 어떤 벌점에서도 k=2는 최적 후보가 되지 않는다. $$\max_\lambda(G(\lambda)-2\lambda)=0$$인데 실제 F(2)는 100이다.

따라서 **개수의 단조성만으로 정확히 K개의 답을 복원할 수는 없다.** F가 필요한 범위에서 이산 볼록성을 가지거나, 목표 K에서 라그랑주 하한이 실제 값과 일치한다는 별도의 근거가 필요하다. 최소화 문제에서 이산 볼록성은 $$F(k+1)-F(k)$$가 감소하지 않는 조건이다. 최대화 문제에서는 부호와 볼록·오목 조건을 맞춰 바꾼다. [USACO Guide의 설명](https://usaco.guide/adv/lagrange)도 개수 탐색 이후의 조건을 별도로 다룬다.

## 벌점 DP의 반환값

구간 비용이 C(j,i)인 분할 DP라면 다음과 같은 형태가 된다. 이 코드는 전이 구조를 보여 주는 $$O(n^2)$$ 기본 구현이다.

```python
def penalized_partition(n, cost, penalty):
    # state[i] = (penalized cost, number of segments)
    state = [(0, 0)] + [None] * n
    for i in range(1, n+1):
        best = None
        for j in range(i):
            value, count = state[j]
            candidate = (value + cost(j, i) + penalty, count+1)
            if best is None or candidate < best:
                best = candidate  # tie: fewer segments
        state[i] = best
    return state[n]

assert penalized_partition(4, lambda j,i: (i-j)**2, 2) == (12, 2)
```

튜플 비교를 사용해 벌점 비용이 같으면 구간 수가 적은 해를 고른다. 비용만 비교하고 개수의 동률 규칙을 정하지 않으면 경계에서 이분 탐색과 복원이 서로 다른 정책을 사용하게 될 수 있다.

## 실제로 빨라지는 조건

벌점 DP 한 번을 T(n)에 계산하고, 필요한 벌점 범위의 크기가 W라면 정수 벌점 이분 탐색 비용은 보통 $$O(T(n)\log W)$$다. 위의 기본 구현은 T(n)이 $$O(n^2)$$이므로, 원래 문제보다 빨라지는지 따로 비교해야 한다. 문제에 따라 벌점 DP 내부에 CHT·누적 최솟값 등의 최적화를 적용한다.

정수 벌점만으로 경계를 찾는 구현은 비용의 정수성과 필요한 기울기 범위도 확인해야 한다. 음수 벌점이 필요한 문제, 실수 경계가 필요한 문제, K가 가능한 개수 범위 밖인 문제를 같은 코드로 처리할 수는 없다. 벌점 범위, 동률 규칙, 이산 볼록성, 복원식 $$F(K)=G(\lambda)-\lambda K$$의 성립 조건을 먼저 정한 뒤 구현해야 한다.
