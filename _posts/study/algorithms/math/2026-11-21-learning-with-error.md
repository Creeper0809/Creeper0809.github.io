---
title: "Learning with Errors"
permalink: /study/algorithms/math/learning-with-error/
categories: ["알고리즘"]
tags: ["수학", "암호학", "Learning With Error"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "작은 오차가 들어간 모듈러 선형식으로 LWE를 정의하고, 장난감 암호화 예제의 복호화 과정을 계산한다."
---

비밀 정수 s에 대해 $$3s\equiv5\pmod{17}$$이라는 식을 받았다고 하자. 3의 역원은 6이므로 $$s\equiv30\equiv13\pmod{17}$$을 바로 구할 수 있다. 그런데 오른쪽 값에 알 수 없는 작은 오차가 섞이면 같은 방식으로 정확한 비밀을 얻기 어려워진다.

## 오차가 섞인 선형식

LWE(Learning with Errors)는 보통 여러 성분을 가진 비밀 벡터 $$s\in\mathbb Z_q^n$$을 사용한다. 공개 표본은 다음 형태다.

$$
b_i=\langle a_i,s\rangle+e_i\pmod q
$$

$$a_i$$는 공개된 벡터, $$e_i$$는 지정한 작은 오차 분포에서 뽑은 값이다. 공격자는 여러 쌍 $$(a_i,b_i)$$를 알고 s나 오차는 모른다. 표본을 행렬로 모으면 $$b=As+e\pmod q$$다.

예를 들어 $$q=17,s=(3,5),a=(2,4),e=-1$$이면 내적은 26이고 공개되는 b는 $$26-1\equiv8\pmod{17}$$이다. 오차가 없는 식을 역으로 푸는 경우와 달리 각 방정식마다 다른 미지 오차도 고려해야 한다.

## 두 가지 문제

**Search-LWE**는 이런 표본에서 비밀 벡터 s를 찾는 문제다. **Decision-LWE**는 주어진 표본들이 LWE 분포에서 나왔는지, a와 b를 각각 균등하게 뽑았는지 구분하는 문제다. 둘 사이의 관계와 격자 문제로부터의 환원에는 모듈러와 오차 분포 등에 대한 조건이 붙는다. [MIT의 LWE 강의 노트](https://people.csail.mit.edu/vinodv/6876-Fall2018/lecture1.pdf)에서 정의와 기본 암호 구성을 확인할 수 있다.

오차를 아무렇게나 크게 넣는다고 좋은 암호가 되지는 않는다. 오차가 지나치게 작으면 공격이 쉬워질 수 있고, 너무 커지면 정상적인 복호화가 실패한다. 차원, 표본 수, 모듈러와 오차 분포를 함께 정해야 한다.

## 한 비트를 숨기는 방식

구조를 보기 위한 간단한 공개키 암호를 생각하자. 공개키에 여러 LWE 표본 $$(a_i,b_i)$$를 두고, 암호화할 때 임의의 일부 표본을 선택한다. 선택된 인덱스 집합을 S라 하면 다음을 보낸다.

$$
u=\sum_{i\in S}a_i\pmod q,\qquad
v=\sum_{i\in S}b_i+\lfloor q/2\rfloor\mu\pmod q
$$

여기서 메시지 비트는 $$\mu\in\{0,1\}$$다. 비밀키를 가진 사람은 다음 차이를 계산한다.

$$
v-\langle u,s\rangle
=\sum_{i\in S}e_i+\lfloor q/2\rfloor\mu\pmod q
$$

선형항은 상쇄되고 오차 합과 메시지의 이동량만 남는다. 결과가 원형 거리로 0에 가까우면 0, $$\lfloor q/2\rfloor$$에 가까우면 1로 읽는다. 오차 합이 두 중심 사이의 간격에 비해 충분히 작아야 한다.

## 작은 수로 복호화 확인하기

$$q=17,s=(3,5)$$로 두고 표본 두 개를 만들자.

| a | 내적 | 오차 e | b |
|---|---:|---:|---:|
| (2, 4) | 26 | -1 | 8 |
| (1, 6) | 33 | 1 | 0 |

두 표본을 모두 선택하면 $$u=(3,10)$$이다. 비트 1에서는 $$v=8+0+8=16\pmod{17}$$이다. $$\langle u,s\rangle=59\equiv8$$이므로 복호화 값은 8이 된다. 비트 0을 암호화하면 복호화 값은 0이다. 이 예제는 두 오차가 상쇄되어 중심에 정확히 도달했다.

```python
q = 17
secret = (3, 5)
samples = [((2, 4), 8), ((1, 6), 0)]

def toy_encrypt(bit, selected):
    u = [sum(samples[i][0][j] for i in selected) % q for j in range(2)]
    v = (sum(samples[i][1] for i in selected) + (q // 2) * bit) % q
    return u, v

def toy_decrypt(u, v):
    value = (v - sum(x*y for x, y in zip(u, secret))) % q
    def distance(center):
        return min((value-center) % q, (center-value) % q)
    return int(distance(q // 2) < distance(0))

assert toy_decrypt(*toy_encrypt(1, [0, 1])) == 1
assert toy_decrypt(*toy_encrypt(0, [0, 1])) == 0
```

이 작은 차원과 고정 표본은 계산 과정을 확인하기 위한 예제다. 실제 암호에서는 안전한 파라미터, 무작위성, 올바른 키·암호문 처리와 검증된 구성을 사용한다. LWE 정의 하나만 구현했다고 바로 안전한 암호 시스템이 완성되지는 않는다.
