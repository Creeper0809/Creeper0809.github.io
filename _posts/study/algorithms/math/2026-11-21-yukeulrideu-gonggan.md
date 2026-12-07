---
title: "유클리드 공간"
permalink: /study/algorithms/math/yukeulrideu-gonggan/
categories: ["알고리즘"]
tags: ["수학", "기하학", "유클리드 공간"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "좌표의 내적으로 길이·거리·각도를 정의하고, 직교 투영과 최소제곱의 관계를 살펴본다."
---

평면의 점 `(3, 4)`와 원점 사이의 거리는 5다. 이를 n차원으로 확장한 좌표 공간이 $$\mathbb R^n$$이다. 여기에 표준 내적을 사용하면 우리가 평면에서 익힌 길이, 각도, 수직의 개념을 같은 방식으로 계산할 수 있다.

## 점과 벡터

점은 위치를 나타내고, 두 점의 차이는 이동량을 나타내는 벡터다. A가 `(1, 2)`, B가 `(4, 6)`이면 A에서 B로 가는 벡터는 `(3, 4)`다. 좌표 표현은 같아 보여도 위치와 이동량을 구분하면 기하 문제의 식을 세우기 쉽다.

벡터는 성분별로 더하고 실수배한다. $$u=(1,2),v=(3,-1)$$이면 $$u+v=(4,1)$$이고 $$2u=(2,4)$$다. 이 연산으로 선형 결합 $$a_1v_1+\cdots+a_kv_k$$를 만들 수 있다.

## 내적에서 길이와 거리로

표준 내적은 대응하는 성분의 곱을 모두 더한 값이다.

$$
\langle u,v\rangle=\sum_{i=1}^n u_i v_i
$$

자기 자신과의 내적에 제곱근을 씌우면 노름, 즉 길이를 얻는다. 두 점 사이의 거리는 차이 벡터의 길이다.

$$
\|u\|=\sqrt{\langle u,u\rangle},\qquad d(A,B)=\|B-A\|
$$

예를 들어 $$(1,2,2)$$의 길이는 $$\sqrt{1+4+4}=3$$이다. 거리 비교만 필요한 알고리즘에서는 제곱근을 계산하지 않고 제곱 거리로 비교할 수 있다. C++ 정수 연산에서는 좌표 차이의 제곱이 자료형 범위를 넘지 않는지도 확인해야 한다.

## 각도와 직교

0이 아닌 두 벡터의 각도는 다음 관계로 정의된다.

$$
\cos\theta=\frac{\langle u,v\rangle}{\|u\|\|v\|}
$$

내적이 0이면 두 벡터는 직교한다. `(1, 2)`와 `(2, -1)`은 내적이 $$2-2=0$$이므로 수직이다. 내적이 양수이면 예각, 음수이면 둔각이다. 방향만 비교할 때는 길이로 나누어 정규화하고, 0벡터는 별도로 처리한다.

## 한 방향으로 투영하기

벡터 v가 u 방향으로 얼마나 뻗어 있는지 알고 싶다면 $$cu$$ 중 v와 가장 가까운 것을 찾는다. 오차 $$v-cu$$가 u에 수직이어야 하므로 다음 식을 얻는다.

$$
\langle v-cu,u\rangle=0
\quad\Longrightarrow\quad
\operatorname{proj}_u v=\frac{\langle v,u\rangle}{\langle u,u\rangle}u
$$

$$v=(3,1),u=(1,1)$$이면 계수는 $$4/2=2$$이고 투영 결과는 `(2, 2)`다. 남은 오차 `(1, -1)`은 u와 내적이 0이다.

```python
def dot(u, v):
    if len(u) != len(v):
        raise ValueError('dimensions must match')
    return sum(x * y for x, y in zip(u, v))

def project(v, u):
    denominator = dot(u, u)
    if denominator == 0:
        raise ValueError('direction must be nonzero')
    scale = dot(v, u) / denominator
    return [scale * x for x in u]

assert project([3, 1], [1, 1]) == [2.0, 2.0]
```

## 부분공간과 최소제곱

여러 벡터의 선형 결합으로 만들 수 있는 집합을 그 벡터들이 생성하는 부분공간이라고 한다. v를 부분공간으로 투영하면 v와의 제곱 거리를 가장 작게 만드는 점을 얻는다. 직교 정규 기저 $$e_1,\ldots,e_k$$가 있다면 투영은 $$\sum_i\langle v,e_i\rangle e_i$$다.

행렬 A의 열이 독립일 때 $$\|Ax-b\|^2$$를 최소화하는 x는 $$A^TAx=A^Tb$$를 만족한다. 잔차 $$b-Ax$$가 A의 모든 열에 수직이라는 조건이다. 실제 수치 계산에서는 정규 방정식을 직접 풀 때 조건수가 악화될 수 있어 QR 분해 등을 사용한다.

유한차원 실수 내적 공간은 직교 정규 기저를 잡으면 이런 유클리드 좌표로 표현할 수 있다. 격자는 그 공간에서 기저의 **정수 계수 조합만** 고른 이산 집합이다. 이 차이는 [Shortest Vector Problem](/study/algorithms/math/shortest-vector-problem/)에서 중요해진다.
