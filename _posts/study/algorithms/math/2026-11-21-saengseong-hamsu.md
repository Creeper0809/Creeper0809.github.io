---
title: "생성 함수"
permalink: /study/algorithms/math/saengseong-hamsu/
categories: ["알고리즘"]
tags: ["수학", "생성 함수", "조합론"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "수열을 다항식의 계수로 저장하고, 동전 조합과 피보나치 점화식을 생성 함수로 계산한다."
---

동전 1원과 2원으로 4원을 만드는 조합은 세 가지다. `1+1+1+1`, `1+1+2`, `2+2`다. 이 문제를 다항식의 곱으로 표현하면 경우의 수를 계수로 읽을 수 있다.

## 지수는 금액, 계수는 경우의 수

1원 동전을 0개, 1개, 2개, … 고르는 선택을 $$1+x+x^2+\cdots$$로 나타낸다. 2원 동전은 $$1+x^2+x^4+\cdots$$다. 두 식을 곱하면 항 하나를 고르는 일이 각 동전 종류의 개수를 고르는 일과 대응한다.

$$
(1+x+x^2+\cdots)(1+x^2+x^4+\cdots)
$$

$$x^4$$를 만드는 곱은 $$x^4\cdot1,x^2\cdot x^2,1\cdot x^4$$다. 따라서 $$x^4$$의 계수는 3이다. 같은 종류 동전의 사용 순서는 세지 않으므로 조합 문제에 맞는 표현이다.

## 수열을 저장하는 식

수열 $$a_0,a_1,a_2,\ldots$$의 보통 생성 함수는 다음 형식적 멱급수다.

$$
A(x)=\sum_{n\ge0}a_nx^n
$$

여기서 x는 계수의 위치를 표시하는 기호로 사용할 수 있다. 특정 실수 x를 대입하지 않는 계수 계산에서는 해석학적 수렴을 먼저 논할 필요가 없다. $$[x^n]A(x)$$는 x의 n제곱 항의 계수를 뜻한다.

덧셈은 같은 위치의 계수를 더한다. 곱셈은 두 위치의 합이 n이 되는 모든 조합을 더한다.

$$
[x^n](A(x)B(x))=\sum_{i=0}^n a_i b_{n-i}
$$

이 식이 합성곱이다. 길이 N까지의 계수를 직접 곱하면 $$O(N^2)$$이고, 다항식 곱셈을 FFT나 NTT로 처리할 수 있는 조건에서는 더 빠르게 계산할 수 있다.

## 선택 제한을 다항식에 넣기

| 선택 조건 | 생성 함수 |
|---|---|
| 값 c를 0번 또는 1번 선택 | $$1+x^c$$ |
| 값 c를 최대 k번 선택 | $$1+x^c+\cdots+x^{kc}$$ |
| 값 c를 제한 없이 선택 | $$1/(1-x^c)$$ |

예를 들어 1원은 최대 2개, 2원은 최대 1개라면 $$(1+x+x^2)(1+x^2)$$다. $$x^4$$의 계수는 1이므로 `1+1+2`만 가능하다.

## 피보나치 점화식 바꾸기

$$F_0=0,F_1=1,F_n=F_{n-1}+F_{n-2}$$로 두고 $$F(x)=\sum_{n\ge0}F_nx^n$$이라 하자. n=2부터 점화식을 더하면 다음과 같다.

$$
\begin{aligned}
F(x)-x&=xF(x)+x^2F(x)\\
F(x)&=\frac{x}{1-x-x^2}
\end{aligned}
$$

왼쪽에서 x를 빼는 이유는 점화식에 포함하지 않은 $$F_1x$$를 제거하기 위해서다. 초기값을 빼지 않으면 다른 수열을 나타내게 된다. 생성 함수는 이런 식으로 점화식을 대수식으로 옮기는 데도 사용한다. [Sedgewick·Flajolet의 생성 함수 장](https://aofa.cs.princeton.edu/30gf/)에서도 선형 점화식과 유리 함수의 관계를 다룬다.

## 계수 계산과 배낭 DP

앞의 동전 문제는 생성 함수를 실제로 전개하지 않고 DP로 계산할 수 있다.

```python
def coin_combinations(coins, target):
    if target < 0 or any(c <= 0 for c in coins):
        raise ValueError('positive coins and nonnegative target required')
    if len(set(coins)) != len(coins):
        raise ValueError('coin denominations must be distinct')
    dp = [0] * (target + 1)
    dp[0] = 1
    for coin in coins:
        for amount in range(coin, target + 1):
            dp[amount] += dp[amount - coin]
    return dp[target]

assert coin_combinations([1, 2], 4) == 3
```

바깥 반복문이 동전 종류를 하나씩 추가하므로 생성 함수의 인수를 차례대로 곱하는 것과 같다. 같은 동전을 반복해서 사용할 수 있게 금액을 오름차순으로 순회한다. 0/1 선택이라면 내림차순으로 순회해 같은 인수를 한 번만 사용해야 한다.
