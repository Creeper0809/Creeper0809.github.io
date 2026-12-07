---
title: "확장 유클리드"
permalink: /study/algorithms/unsorted/hwagjang-yukeulrideu/
categories: ["알고리즘"]
tags: ["정수론", "확장 유클리드"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "최대공약수를 두 정수의 선형 결합으로 나타내고, 모듈러 역원과 일차 디오판토스 방정식에 적용한다."
---

30과 18의 최대공약수는 6이다. 여기에 정수 x, y를 붙여 $$30x+18y=6$$을 만족시키고 싶다면 어떻게 구할까? 한 가지 답은 $$x=-1,y=2$$다. 확장 유클리드 알고리즘은 최대공약수를 구하면서 이 계수도 함께 찾는다.

## 나머지 계산을 거꾸로 읽기

유클리드 알고리즘을 적용하면 다음과 같다.

$$
\begin{aligned}
30&=18\times1+12\\
18&=12\times1+6\\
12&=6\times2
\end{aligned}
$$

마지막 0이 아닌 나머지 6을 앞의 식으로 치환한다.

$$
6=18-12=18-(30-18)=-30+2\cdot18
$$

따라서 최대공약수와 함께 계수 `(-1, 2)`를 얻는다. 일반적으로 $$ax+by=\gcd(a,b)$$를 만족하는 정수 x, y가 존재한다. 이를 베주 항등식이라고 한다.

## 계수가 바뀌는 식

$$a=qb+r$$이고 다음 단계에서 $$bx'+ry'=g$$를 구했다고 하자. r 대신 a-qb를 넣으면 다음과 같다.

$$
g=bx'+(a-qb)y'=ay'+b(x'-qy')
$$

따라서 이전 단계의 계수는 $$x=y',\ y=x'-qy'$$다. 재귀의 끝에서는 $$a\cdot1+0\cdot0=a$$이므로 계수가 `(1, 0)`이다.

## 반복문 구현

아래 구현은 음수 입력도 절댓값으로 계산한 뒤 계수의 부호를 복구한다. `(0, 0)`에서는 관례적으로 최대공약수 0과 계수 `(1, 0)`을 반환한다.

```python
def extended_gcd(a, b):
    r0, r1 = abs(a), abs(b)
    x0, x1 = 1, 0
    y0, y1 = 0, 1
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return r0, x0 if a >= 0 else -x0, y0 if b >= 0 else -y0

g, x, y = extended_gcd(30, 18)
assert (g, x, y) == (6, -1, 2)
```

나머지를 줄이는 단계는 일반 유클리드 알고리즘과 같고, 양의 입력에 대한 반복 횟수는 $$O(\log\min(a,b))$$다. 큰 정수에서는 한 번의 나눗셈 비용도 별도로 고려한다.

## 모듈러 역원

$$ax\equiv1\pmod m$$을 만족하는 x가 a의 역원이다. 이는 $$ax+my=1$$인 정수 해를 찾는 것과 같으므로 $$\gcd(a,m)=1$$일 때 존재한다.

```python
def inverse_mod(a, m):
    if m <= 1:
        raise ValueError('modulus must be greater than 1')
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise ValueError('inverse does not exist')
    return x % m

assert inverse_mod(3, 11) == 4
```

$$3\cdot4=12\equiv1\pmod{11}$$이다. 모듈러가 소수가 아니어도 a와 서로소이면 이 방법을 사용할 수 있다.

## 일차 디오판토스 방정식

$$ax+by=c$$에서 a, b가 둘 다 0이 아니라고 하자. $$g=\gcd(a,b)$$가 c를 나누지 못하면 정수 해가 없다. 나눌 수 있다면 베주 계수에 c/g를 곱해 해 하나 $$(x_0,y_0)$$를 얻는다.

모든 해는 정수 t에 대해 다음과 같다.

$$
x=x_0+\frac bg t,\qquad y=y_0-\frac ag t
$$

예를 들어 $$30x+18y=12$$의 해 하나는 `(-2, 4)`이고, 전체 해는 $$x=-2+3t,\ y=4-5t$$다. x와 y가 음이 아니어야 하는 문제에서는 이 두 부등식으로 t의 범위를 교차시켜야 한다.
