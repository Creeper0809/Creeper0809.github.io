---
title: "Shortest Vector Problem"
permalink: /study/algorithms/math/shortest-vector-problem/
categories: ["알고리즘"]
tags: ["수학", "암호학", "선형대수학", "Shortest Vector Problem"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "격자의 기저와 정수 조합을 구분하고, 짧은 기저가 최단 벡터를 바로 주지 않는 이유를 예제로 설명한다."
---

기저 벡터가 `(10, 1)`과 `(9, 1)`이라고 하자. 두 벡터는 모두 길이가 9보다 크지만, 첫 번째에서 두 번째를 빼면 `(1, 0)`을 얻는다. **격자에서 짧은 벡터를 찾으려면 기저 벡터들의 정수 조합도 살펴봐야 한다.**

## 격자는 정수 계수 조합

서로 선형 독립인 벡터 $$b_1,\ldots,b_n\in\mathbb R^m$$이 생성하는 격자는 다음 집합이다.

$$
\mathcal L(B)=\left\{\sum_{i=1}^n z_i b_i\;:\;z_i\in\mathbb Z\right\}
$$

계수에 모든 실수를 허용하면 부분공간이 되고, 정수만 허용하면 점들이 떨어져 있는 격자가 된다. 여기서 n은 격자의 랭크이고 m은 격자가 놓인 공간의 차원이다.

기저는 유일하지 않다. 앞의 예에서 $$b_1-b_2=(1,0)$$과 $$b_2-9(b_1-b_2)=(0,1)$$을 얻으므로 이 두 긴 벡터도 정수 평면 $$\mathbb Z^2$$ 전체를 생성한다. 기저의 모양이 비스듬하다고 해서 격자에 짧은 벡터가 없는 것은 아니다.

## 0벡터를 제외해야 하는 이유

모든 계수를 0으로 두면 길이가 0인 벡터를 항상 얻는다. 최단 벡터 문제(SVP)는 이를 제외하고 가장 짧은 벡터를 찾는다.

$$
\lambda_1(\mathcal L)=\min_{v\in\mathcal L\setminus\{0\}}\|v\|
$$

보통 유클리드 노름을 사용하지만, 다른 노름으로 정의할 수도 있다. 위의 격자는 정수 좌표를 가지므로 0이 아닌 벡터의 길이가 1보다 작을 수 없다. `(1, 0)`을 이미 찾았으므로 최단 길이는 정확히 1이다.

## 작은 범위의 완전 탐색

아래 코드는 두 기저의 계수를 `[-bound, bound]`에서만 검색한다. 예제를 확인하는 코드이며, 임의의 기저에 대한 정확한 SVP 알고리즘은 아니다. 입력에 따라 최단 벡터를 표현하는 계수가 검색 범위 밖에 있을 수 있다.

```python
def shortest_in_box(b1, b2, bound):
    best = None
    best_norm2 = None
    for a in range(-bound, bound + 1):
        for b in range(-bound, bound + 1):
            if a == 0 and b == 0:
                continue
            v = (a*b1[0] + b*b2[0], a*b1[1] + b*b2[1])
            norm2 = v[0]*v[0] + v[1]*v[1]
            if best_norm2 is None or norm2 < best_norm2:
                best, best_norm2 = v, norm2
    return best, best_norm2

assert shortest_in_box((10, 1), (9, 1), 2)[1] == 1
```

n개 계수를 각각 같은 범위에서 검사하면 조합 수가 $$(2M+1)^n$$으로 늘어난다. 차원이 커질 때 단순 열거가 어려워지는 이유가 여기에 있다.

## 기저 축약과 근사

좋지 않은 기저를 더 짧고 덜 기울어진 기저로 바꾸는 작업을 기저 축약이라고 한다. 2차원에서는 긴 벡터에서 짧은 벡터의 적절한 정수배를 빼는 가우스 축약을 반복할 수 있다. 높은 차원의 LLL은 직교화 정보와 크기 감소 조건을 이용해 기저를 정리한다.

LLL이 주는 짧은 벡터가 항상 정확한 최단 벡터인 것은 아니다. 정확한 최단값을 찾는 문제와, 최단값의 일정 배수 이내인 벡터를 찾는 근사 문제를 구분해야 한다. 근사비를 $$\gamma$$라고 하면 목표는 $$0<\|v\|\le\gamma\lambda_1(\mathcal L)$$이다.

## CVP·LWE와의 관계

CVP는 격자 밖의 목표점 t에 가장 가까운 격자 벡터를 찾는다. SVP는 원점으로부터 가장 가까운 **0이 아닌** 격자 벡터를 찾는다. CVP의 목표점을 단순히 원점으로 놓으면 답이 0이 되어 SVP와 같아지지 않는다.

LWE에서는 선형 관계에 작은 오차를 섞는다. 격자 문제와의 난이도 연결은 오차 분포·차원·모듈러·근사비와 환원의 조건에 따라 달라진다. [Regev의 격자 강의 목록](https://cims.nyu.edu/~regev/teaching.php)은 이 정의와 환원을 이어서 공부할 때 참고할 수 있다.
