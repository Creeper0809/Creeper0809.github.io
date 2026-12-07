---
title: "Chinese Remainder Theorem"
permalink: /study/algorithms/math/chinese-remainder-theorem/
math: true
toc: true
excerpt: "중국인의 나머지 정리(Chinese Remainder Theorem, CRT)는 **\"여러 개의 제약 조건(나머지)이 있을 때, 이를 모두 만족하는 하나의 수(전체)를 찾을 수 있는가?\"**라는 질문에 대한 수학적 대답이다."
categories: ["알고리즘"]
tags: ["수학", "중국인의 나머지 정리", "정수론"]
---

[상위 페이지 · Math](/study/algorithms/math/)

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

- [모듈러 연산](/study/algorithms/math/modyulreo-yeonsan/): 합동식과 나머지 연산의 기본 성질
- [Euclidean Algorithm](/study/algorithms/math/euclidean-algorithm/): 최대공약수 계산과 확장 유클리드 호제법 기초
</div>

### 배경지식

- [모듈러 연산](/study/algorithms/math/modyulreo-yeonsan/)

## 1. 개요

중국인의 나머지 정리(Chinese Remainder Theorem, CRT)는 **"여러 개의 제약 조건(나머지)이 있을 때, 이를 모두 만족하는 하나의 수(전체)를 찾을 수 있는가?"**라는 질문에 대한 수학적 대답이다.

고대 중국의 수학서 <손자산경(孫子算經)>에 나오는 유명한 문제에서 유래했다:

> "물건이 있는데 개수는 알지 못한다. 3개씩 세면 2개가 남고, 5개씩 세면 3개가 남고, 7개씩 세면 2개가 남는다. 물건은 총 몇 개인가?"
> 

이 문제를 현대적 수식으로 바꾸면 다음과 같은 연립 합동식이 된다:

$$
\begin{cases}
x \equiv 2 \pmod 3 \\
x \equiv 3 \pmod 5 \\
x \equiv 2 \pmod 7
\end{cases}
$$

## 1.1 정리의 핵심 조건과 내용

이 문제를 현대적 수식으로 바꾸면 다음과 같은 연립 합동식이 된다:

$$
\begin{cases}
x \equiv 2 \pmod 3 \\
x \equiv 3 \pmod 5 \\
x \equiv 2 \pmod 7
\end{cases}
$$

## 1.2 정리의 핵심 조건과 내용

CRT가 성립하기 위한 가장 중요한 전제 조건은 **모듈러 값들이 서로소**여야 한다는 것이다.

## 2. 정의

정수 $$n_1, n_2, ..., n_k$$가 쌍마다 서로소, 즉 모든 $$i ≠ j$$에 대해 $$gcd(n_i, n_j) = 1$$이라고 하자.

이때, 임의의 정수 $$a_1, a_2, ..., a_k$$에 대하여 다음 연립 합동식은:

$$
\begin{cases}
x \equiv a_1 \pmod{n_1} \\
x \equiv a_2 \pmod{n_2} \\
\vdots \\
x \equiv a_k \pmod{n_k}
\end{cases}
$$

- **존재성 (Existence):** 위 식을 만족하는 해 x가 반드시 존재한다.
- **유일성 (Uniqueness):** 그 해 x는 $$N = n_1 × n_2 × ... × n_k$$ 법 안에서 유일하다. (즉, 일반해는 $$x \equiv x_0 \pmod N$$ 꼴이다.)

**핵심:** 각 부분의 정보(나머지)를 합치면 전체 정보(원래 수)를 완벽하게 복원할 수 있다는 뜻이다.

## 3. 증명

<aside class="notion-callout notion-callout--with-icon" markdown="1">
💡
{: .notion-callout__icon aria-hidden="true"}

**베주 항등식**

a, b가 정수이고 d = gcd(a, b)일 때, ax + by = d를 만족하는 정수 x, y가 항상 존재한다

</aside>

## 3.1 존재성

조건을 만족하는 해 $$x$$가 실제로 존재함을 구성적으로 증명한다.

1. **부분 곱 정의:** 각 $$i$$에 대하여 $$N_i$$를 $$n_i$$를 제외한 나머지 모든 모듈러의 곱으로 정의한다.
    
    $$
    N_i = \frac{N}{n_i} = n_1 n_2 \cdots n_{i-1} n_{i+1} \cdots n_k
    $$
    
2. **서로소 확인:** $$n_i$$들은 모두 쌍마다 서로소이므로, $$N_i$$와 $$n_i$$는 공약수를 갖지 않는다.
    
    $$
    \gcd(N_i, n_i) = 1
    $$
    
3. **역원 존재:** $$\gcd(N_i, n_i) = 1$$이므로, 베주 항등식에 의해 법 $$n_i$$에 대한 $$N_i$$의 곱셈 역원 $$y_i$$가 반드시 존재한다.
    
    $$
    N_i \cdot y_i \equiv 1 \pmod{n_i}
    $$
    
4. **해의 구성:** 다음과 같이 $$x$$를 설정한다.
    
    $$
    x = \sum_{i=1}^{k} a_i N_i y_i = a_1 N_1 y_1 + a_2 N_2 y_2 + \cdots + a_k N_k y_k
    $$
    
5. **검증:** 이 $$x$$가 $$j$$번째 합동식 $$x \equiv a_j \pmod{n_j}$$를 만족하는지 확인한다. 위 식을 법 $$n_j$$로 보면:
    - $$i \neq j$$인 항: $$N_i$$는 $$n_j$$를 인수로 포함하므로 $$a_i N_i y_i \equiv 0 \pmod{n_j}$$이다.
    - $$i = j$$인 항: $$N_j y_j \equiv 1 \pmod{n_j}$$이므로, $$a_j N_j y_j \equiv a_j \cdot 1 \equiv a_j \pmod{n_j}$$이다.

결과적으로 나머지 항들은 모두 사라지고 $$x \equiv a_j \pmod{n_j}$$만 남게 되므로, 이 $$x$$는 연립 합동식의 해가 된다.

## 3.2 유일성

법 $$N$$ 안에서 해가 하나뿐임을 증명한다.

1. **가정:** 두 정수 $$x$$와 $$x'$$이 주어진 연립 합동식의 해라고 가정한다. 즉, 모든 $$i = 1, \ldots, k$$에 대해 다음이 성립한다.
    
    $$
    x \equiv a_i \pmod{n_i}, \quad x' \equiv a_i \pmod{n_i}
    $$
    
2. **차이 계산:** 두 식을 빼면 다음과 같다. 즉, $$x - x'$$은 모든 $$n_i$$로 나누어떨어진다.
    
    $$
    x - x' \equiv 0 \pmod{n_i}
    $$
    
3. **최소공배수 적용:** $$x - x'$$이 $$n_1, n_2, \ldots, n_k$$ 모두의 배수이므로, $$x - x'$$은 $$n_i$$들의 최소공배수(LCM)의 배수이다.
    
    $$
    x - x' \equiv 0 \pmod{\text{lcm}(n_1, n_2, \ldots, n_k)}
    $$
    
4. **서로소 조건 활용:** $$n_i$$들이 쌍마다 서로소이므로, 최소공배수는 단순히 모든 수의 곱과 같다.
    
    $$
    \text{lcm}(n_1, \ldots, n_k) = n_1 \times \cdots \times n_k = N
    $$
    
5. **결론:** 따라서 다음이 성립한다. 즉, 임의의 두 해 $$x, x'$$은 법 $$N$$에 대해 서로 합동이므로, 법 $$N$$ 안에서 해는 유일하다.
    
    $$
    x - x' \equiv 0 \pmod{N} \iff x \equiv x' \pmod{N}
    $$
    

## 4. 알고리즘

CRT의 강력함은 해가 존재한다는 것뿐만 아니라, 해를 구하는 **구체적인 알고리즘**을 제공한다는 점에 있다. 이 과정은 **가우스의 방법**이라고도 불린다.

## 4.1. 단계별 계산 절차

1. **전체 곱 계산:** 모든 모듈러 값의 곱 N을 구한다.
    
    $$
    N = n_1 \times n_2 \times \dots \times n_k
    $$
    
2. **부분 곱 계산:** 각 $$n_i$$를 제외한 나머지 수들의 곱 $$N_i$$를 구한다.
    
    $$
    N_i = \frac{N}{n_i}
    $$
    
3. **모듈러 역원 계산:** 각 $$N_i$$에 대해, 법 $$n_i$$에서의 역원 $$y_i$$를 구한다. 이는 확장 유클리드 호제법을 사용해 찾는다.
    
    $$
    N_i \cdot y_i \equiv 1 \pmod{n_i}
    $$
    
4. **최종 해 구성:** 다음 공식을 통해 해 x를 계산한다.
    
    $$
    x = \sum_{i=1}^{k} (a_i \cdot N_i \cdot y_i) \pmod N
    $$
    

## 4.2 작동 원리 (직관)

각 항 $$(aᵢ \cdot Nᵢ \cdot yᵢ)$$는 일종의 **스위치** 역할을 한다.

- **i번째 모듈러(**$$n_i$$**)에 대해서는:** $$N_i \cdot y_i \equiv 1$$이므로, $$a_i \cdot 1 = a_i$$가 남는다.
- **다른 모듈러(**$$n_j, j ≠ i$$**)에 대해서는:** $$N_i$$가 $$n_j$$를 약수로 포함하므로, 0이 되어 사라진다.

결과적으로 각 $$n_i$$에 대해 $$a_i$$라는 나머지 값만 정확히 살아남게 된다.

## 5. 예제

앞서 언급한 손자산경 문제를 실제로 풀어보자.

$$
x \equiv 2 \pmod 3, \quad x \equiv 3 \pmod 5, \quad x \equiv 2 \pmod 7
$$

1. **N 계산:**
    
    $$
    N = 3 \times 5 \times 7 = 105
    $$
    
2. $$N_i$$**계산:**
    - $$N_1 = 105 / 3 = 35$$
    - $$N_2 = 105 / 5 = 21$$
    - $$N_3 = 105 / 7 = 15$$
3. **역원** $$y_i$$ **계산:**
    - $$35 \cdot y_1 \equiv 1 \pmod 3 \rightarrow 2 \cdot y_1 \equiv 1 \rightarrow y_1 = 2\ (2×2=4 \equiv 1)$$
    - $$21 \cdot y_2 \equiv 1 \pmod 5 \rightarrow 1 \cdot y_2 \equiv 1 \rightarrow y_2 = 1$$
    - $$15 \cdot y_3 \equiv 1 \pmod 7 \rightarrow 1 \cdot y_3 \equiv 1 \rightarrow y_3 = 1$$
4. **조합:**
    
    $$
    x = (2 \cdot 35 \cdot 2) + (3 \cdot 21 \cdot 1) + (2 \cdot 15 \cdot 1)
    $$
    
    $$
    x = 140 + 63 + 30 = 233
    $$
    
5. **최종 해:**
    
    $$
    x \equiv 233 \pmod{105} \Rightarrow 23
    $$
    

**정답: 23** (검산: $$23 \div 3 = 7...2$$, $$23 \div 5 = 4...3$$, $$23 \div 7 = 3...2$$)

## 6. Garner's Algorithm

표준 CRT 공식은 $$N = n_1 \times \cdots \times n_k$$를 계산해야 하므로, $$n_i$$가 많거나 크면 $$N$$이 오버플로우를 일으킬 수 있어 컴퓨터 구현 시 비효율적이다

가너 알고리즘은 **큰 수 N을 직접 구하지 않고** 계수를 하나씩 찾아가는 혼합 기수 표현을 사용한다.

## 6.1 혼합 기수 표현

해 $$x$$를 다음과 같은 형태로 표현:

$$
x = c_1 + c_2 n_1 + c_3 n_1 n_2 + \cdots + c_k (n_1 \cdots n_{k-1})
$$

여기서 각 계수 $$c_i$$는 $$0 \leq c_i < n_i$$ 범위를 만족한다

## 6.2 알고리즘 절차

1. **초기값 설정:** $$c_1 = a_1$$로 설정
2. **반복 계산:** $$i = 2, 3, \ldots, k$$에 대해 다음을 수행:
    - $$u = a_i$$로 초기화
    - $$j = 1, 2, \ldots, i-1$$에 대해 반복:
        
        $$
        u = (u - c_j) \cdot (n_j)^{-1} \pmod{n_i}
        $$
        
        여기서 $$(n_j)^{-1}$$은 법 $$n_i$$에서 $$n_j$$의 모듈러 역원
        
    - $$c_i = u$$로 설정
3. **최종 해 구성:** 계수들을 조합하여 해를 구성:
    
    $$
    x = c_1 + c_2 n_1 + c_3 n_1 n_2 + \cdots + c_k (n_1 \cdots n_{k-1})
    $$
    

### 6.2.1 장점

- **메모리 효율성:** 계산 과정에서 숫자가 개별 모듈러 값들보다 크게 커지지 않음
- **오버플로우 방지:** 큰 수 $$N$$을 직접 계산하지 않아 오버플로우 위험 감소
- **구현 효율성:** 실제 프로그래밍 환경에서 더 안정적이고 효율적인 구현 가능

## 6.3 예제

손자산경 문제에 가너 알고리즘 적용:

$$
x \equiv 2 \pmod 3, \quad x \equiv 3 \pmod 5, \quad x \equiv 2 \pmod 7
$$

1. **초기값:** $$c_1 = a_1 = 2$$
2. $$c_2$$ **계산:**
    - $$u = a_2 = 3$$
    - $$u = (3 - 2) \cdot 3^{-1} \pmod 5 = 1 \cdot 2 \pmod 5 = 2$$ (여기서 $$3^{-1} \equiv 2 \pmod 5$$)
    - $$c_2 = 2$$
3. $$c_3$$ **계산:**
    - $$u = a_3 = 2$$
    - $$u = (2 - 2) \cdot 3^{-1} \pmod 7 = 0$$ (여기서 $$3^{-1} \equiv 5 \pmod 7$$)
    - $$u = (0 - 2) \cdot 5^{-1} \pmod 7 = (-2) \cdot 3 \pmod 7 = 5 \cdot 3 \pmod 7 = 1$$ (여기서 $$5^{-1} \equiv 3 \pmod 7$$)
    - $$c_3 = 1$$
4. **최종 해:**
    
    $$
    x = 2 + 2 \cdot 3 + 1 \cdot 3 \cdot 5 = 2 + 6 + 15 = 23
    $$
    

결과는 표준 방법과 동일하지만, 큰 수 $$N = 105$$를 직접 사용하지 않음

## 7. 일반화된 중국인의 나머지 정리

표준 CRT는 $$n_i$$들이 **쌍마다 서로소**일 때만 적용된다. 하지만 실제 문제에서는 모듈러 값들이 서로소가 아닌 경우도 존재한다. 이런 경우를 다루는 것이 일반화된 CRT이다.

## 7.1 해의 존재 조건

두 합동식 $$x \equiv a_1 \pmod{n_1}$$과 $$x \equiv a_2 \pmod{n_2}$$가 주어졌을 때, 해가 존재하기 위한 필요충분조건은 다음과 같다.

$$
a_1 \equiv a_2 \pmod{\gcd(n_1, n_2)}
$$

즉, 두 나머지의 차이 $$a_1 - a_2$$가 두 모듈러의 최대공약수 $$\gcd(n_1, n_2)$$로 나누어떨어져야 한다.

## 7.2 해의 형태

위 조건을 만족하면 해가 유일하게 존재하며, 그 해는 전체 곱 $$N = n_1 \times n_2$$가 아니라 **최소공배수** $$\text{lcm}(n_1, n_2)$$ 법 안에서 유일하다.

$$
x \equiv x_0 \pmod{\text{lcm}(n_1, n_2)}
$$

## 7.3 풀이 방법

여러 개의 합동식이 주어진 경우, 다음과 같이 단계적으로 해결한다.

1. 처음 두 합동식을 하나의 합동식으로 합친다.
2. 합쳐진 합동식과 세 번째 합동식을 다시 합친다.
3. 이 과정을 모든 합동식에 대해 반복한다.

각 단계에서 해의 존재 조건을 확인하고, 조건을 만족하지 않으면 연립 합동식은 해를 갖지 않는다.

## 7.4 예제

다음 연립 합동식을 풀어보자.

$$
\begin{cases}
x \equiv 2 \pmod{6} \\
x \equiv 3 \pmod{9}
\end{cases}
$$

1. **최대공약수 계산:** $$\gcd(6, 9) = 3$$
2. **조건 확인:** $$2 \equiv 3 \pmod{3}$$인지 확인한다. $$2 - 3 = -1$$은 3으로 나누어떨어지지 않으므로, 이 연립 합동식은 해를 갖지 않는다.

다른 예제로, 다음 연립 합동식을 살펴보자.

$$
	\begin{cases}
x \equiv 2 \pmod{6} \\
x \equiv 5 \pmod{9}
\end{cases}
$$

1. **최대공약수 계산:** $$\gcd(6, 9) = 3$$
2. **조건 확인:** $$2 \equiv 5 \pmod{3}$$인지 확인한다. $$2 \equiv 2 \pmod{3}$$, $$5 \equiv 2 \pmod{3}$$이므로 조건을 만족한다.
3. **해 구하기:** 확장 유클리드 호제법과 조합을 통해 해를 구하면 $$x \equiv 14 \pmod{18}$$이다. (여기서 $$\text{lcm}(6, 9) = 18$$)

**정답:** $$x = 14, 32, 50, \ldots$$ (법 18에서 유일)
