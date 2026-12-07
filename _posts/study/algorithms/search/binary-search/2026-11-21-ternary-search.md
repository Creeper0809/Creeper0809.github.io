---
title: "Ternary Search"
permalink: /study/algorithms/search/binary-search/ternary-search/
categories: ["알고리즘"]
tags: ["탐색", "이분 탐색"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "단봉 함수에서 두 점의 값을 비교해 구간을 줄이고, 실수 탐색과 정수 탐색의 종료 조건을 구분한다."
---

$$f(x)=(x-3)^2+2$$는 x=3까지 감소하고 그 뒤 증가한다. 이처럼 한 번 내려갔다가 올라오는 함수에서 최솟값의 위치를 찾을 때 삼분 탐색을 사용할 수 있다.

## 두 점으로 버릴 구간 정하기

구간 `[l, r]` 안에 $$m_1=l+(r-l)/3$$, $$m_2=r-(r-l)/3$$을 잡는다. $$m_1<m_2$$다.

- $$f(m_1)<f(m_2)$$이면 최솟값을 m₂ 오른쪽에서 찾을 필요가 없다. r을 m₂로 줄인다.
- $$f(m_1)>f(m_2)$$이면 l을 m₁으로 늘린다.
- 두 값이 같으면, 아래의 단봉 조건에서 두 점 사이에 최솟값을 남길 수 있다.

여기서는 최솟값 구간의 왼쪽에서 값이 계속 감소하고 오른쪽에서 계속 증가하는 형태를 가정한다. 최솟값과 무관한 평평한 구간까지 허용하면 같은 값만 보고 한쪽을 버리는 논리가 성립하지 않을 수 있다. 예를 들어 `3, 3, 3, 2, 1`에서는 앞의 같은 두 값 사이에 최솟값이 없다.

## 실수 구간 구현

```python
def ternary_real(f, left, right, iterations=160):
    if left > right:
        raise ValueError('invalid interval')
    for _ in range(iterations):
        m1 = left + (right-left) / 3
        m2 = right - (right-left) / 3
        if f(m1) <= f(m2):
            right = m2
        else:
            left = m1
    x = (left + right) / 2
    return x, f(x)

x, value = ternary_real(lambda x: (x-3)**2+2, -10, 10)
assert abs(x-3) < 1e-6 and abs(value-2) < 1e-10
```

이상적인 실수 연산에서 반복마다 구간 길이가 2/3로 줄어든다. 초기 길이가 L이면 k번 뒤의 길이는 $$L(2/3)^k$$다. 다만 부동소수점에서는 표현 가능한 간격보다 작게 줄일 수 없고, 함수값의 반올림도 비교에 영향을 준다. 좌표 오차와 함수값 오차는 별개의 조건이다.

## 정수 구간에서는 마지막 후보를 모두 비교

정수 나눗셈으로 중간점을 만들면 구간이 작을 때 같은 점이 반복될 수 있다. 충분히 작아지면 탐색을 멈추고 남은 정수를 전부 확인한다.

```python
def ternary_integer(f, left, right):
    if left > right:
        raise ValueError('invalid interval')
    while right - left > 3:
        third = (right-left) // 3
        m1, m2 = left + third, right - third
        if f(m1) <= f(m2):
            right = m2
        else:
            left = m1
    x = min(range(left, right+1), key=lambda i: (f(i), i))
    return x, f(x)
```

함수 한 번 평가하는 비용을 T라 하면 전체 시간은 $$O(T\log(R-L+1))$$이다. 이 구현은 최적값을 갖는 위치 하나를 반환한다. 같은 최솟값을 갖는 모든 위치나 가장 왼쪽 위치까지 보장하려면 그 조건에 맞는 탐색이 필요하다.

## 이분 탐색과의 선택

정수 함수가 이산 볼록이고 $$f(i+1)-f(i)$$가 감소하지 않는다면, `f(mid) <= f(mid+1)`을 이용해 최소 위치를 이분 탐색할 수 있다. 실수 함수에서도 도함수의 부호가 단조이고 계산 가능하면 $$f'(x)=0$$의 경계를 찾을 수 있다.

삼분 탐색을 쓰기 전에 입력 구간에서 단봉성이 보장되는지 먼저 확인해야 한다. 최솟값이 여러 봉우리 사이에 흩어진 함수에서는 일부 구간을 버린 순간 정답을 놓칠 수 있다. 최댓값을 찾으려면 비교 방향을 뒤집고 봉우리가 하나인 조건을 사용한다.
