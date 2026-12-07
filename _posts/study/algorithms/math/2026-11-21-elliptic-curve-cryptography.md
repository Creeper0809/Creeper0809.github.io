---
title: "Elliptic Curve Cryptography"
permalink: /study/algorithms/math/elliptic-curve-cryptography/
categories: ["알고리즘"]
tags: ["수학", "암호학", "Elliptic Curve Cryptography"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "유한체 위 타원곡선의 점 덧셈과 스칼라 곱을 직접 계산하고, 공개키와 공유 비밀이 만들어지는 과정을 살펴본다."
---

타원곡선 암호에서는 곡선 위의 점을 더하는 연산을 정의한다. 기준점 P를 여러 번 더해 $$Q=dP$$를 구하는 것은 빠르게 할 수 있지만, 적절한 큰 군에서 P와 Q만 보고 d를 찾는 문제는 어렵다고 가정한다. 이 d를 비밀키로 사용할 수 있다.

## 유한체 위의 곡선

소수 $$p>3$$에 대해 다음 형태의 곡선을 생각하자.

$$
y^2\equiv x^3+ax+b\pmod p
$$

$$4a^3+27b^2\not\equiv0\pmod p$$이면 이 형태의 곡선에 특이점이 없다. 이 식을 만족하는 점들과 무한원점 $$\mathcal O$$를 모으면 점 덧셈에 대한 군을 만들 수 있다. 무한원점은 덧셈의 항등원이다. 유한체와 곡선 연산의 정의는 [SEC 1](https://www.secg.org/sec1-v2.pdf)의 수학적 기초 절에 정리되어 있다.

예제로 $$p=17,a=2,b=2$$를 쓰자. `(5, 1)`을 대입하면 왼쪽은 1이고 오른쪽은 $$125+10+2=137\equiv1$$이므로 곡선 위의 점이다.

## 두 점 더하기

서로 다른 점 $$P=(x_1,y_1),Q=(x_2,y_2)$$에서 $$x_1\ne x_2$$이면 기울기에 해당하는 값을 계산한다.

$$
\lambda=(y_2-y_1)(x_2-x_1)^{-1}\pmod p
$$

여기서 나눗셈은 유한체의 역원을 곱하는 것이다. 결과 점 R의 좌표는 다음과 같다.

$$
x_3=\lambda^2-x_1-x_2,\qquad
y_3=\lambda(x_1-x_3)-y_1\pmod p
$$

같은 점을 두 배 할 때는 $$\lambda=(3x_1^2+a)(2y_1)^{-1}$$을 사용한다. P와 -P를 더하거나 y=0인 점을 두 배 하면 무한원점이다.

## P, 2P, 3P 계산

$$P=(5,1)$$을 두 배 해 보자. 분자는 $$3\cdot25+2=77\equiv9$$이고 2의 역원은 9다. 따라서 $$\lambda=9\cdot9\equiv13$$이다.

$$
x_{2P}=13^2-10\equiv6,\qquad
y_{2P}=13(5-6)-1\equiv3
$$

따라서 $$2P=(6,3)$$이다. 여기에 P를 한 번 더하면 기울기는 2이고 $$3P=(10,6)$$을 얻는다.

## 두 배와 덧셈으로 스칼라 곱

d번 반복해서 더하면 d가 커질 때 너무 느리다. d의 이진수 자리를 읽으며 점을 두 배 하고 필요한 자리에서만 누적하면 $$O(\log d)$$회의 군 연산으로 계산할 수 있다.

```python
P_MOD, A_COEFF = 17, 2

def point_add(p, q):
    if p is None:
        return q
    if q is None:
        return p
    x1, y1 = p
    x2, y2 = q
    if x1 == x2 and (y1 + y2) % P_MOD == 0:
        return None
    if p == q:
        slope = (3*x1*x1 + A_COEFF) * pow(2*y1, -1, P_MOD)
    else:
        slope = (y2-y1) * pow(x2-x1, -1, P_MOD)
    slope %= P_MOD
    x3 = (slope*slope-x1-x2) % P_MOD
    return x3, (slope*(x1-x3)-y1) % P_MOD

def scalar_mul(k, point):
    if k < 0:
        raise ValueError('nonnegative scalar required')
    result = None
    while k:
        if k & 1:
            result = point_add(result, point)
        point = point_add(point, point)
        k >>= 1
    return result

assert scalar_mul(2, (5, 1)) == (6, 3)
assert scalar_mul(3, (5, 1)) == (10, 6)
```

이 코드는 작은 곡선의 연산 확인용이다. 비밀 값에 따른 분기와 실행 시간, 점 검증 등을 고려하지 않았으므로 실제 암호 구현에는 사용하지 않는다.

## ECDH의 공유 비밀

Alice가 비밀 a와 공개점 $$A=aP$$를, Bob이 비밀 b와 공개점 $$B=bP$$를 만든다. Alice는 $$aB$$를 계산하고 Bob은 $$bA$$를 계산한다. 둘 다 $$abP$$이므로 같은 점을 얻는다.

이 예제에서 a=2, b=3이면 공개점은 각각 `(6, 3)`, `(10, 6)`이고 공유점은 $$6P=(16,13)$$이다. 실제 프로토콜에서는 공유점에서 키를 유도하고, 상대 공개키의 유효성과 인증도 확인한다. ECDH만으로 상대의 신원이 확인되는 것은 아니다.

타원곡선 암호는 이런 군 연산을 사용하는 여러 구성의 바탕이다. 키 교환, 서명, 암호화를 각각 구분해야 하며, 기저점의 위수와 곡선 파라미터도 보안 조건에 포함된다.
