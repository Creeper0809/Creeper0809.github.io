---
title: "비트(Bit) 기초"
permalink: /study/algorithms/unsorted/biteu-bit-haggaeron/
categories: ["알고리즘"]
tags: ["비트 연산", "비트(Bit) 학개론"]
math: true
toc: true
toc_sticky: true
last_modified_at: 2026-12-08
excerpt: "정수를 비트로 표현하고, 마스크로 원소를 추가·삭제하며 부분집합을 순회하는 방법을 정리한다."
---

정수 13을 이진수로 쓰면 `1101`이다. 오른쪽부터 각 자리는 $$2^0,2^1,2^2,2^3$$을 뜻하므로 $$13=8+4+1$$이다. 각 자리를 켜짐과 꺼짐으로 읽으면 이 정수 하나로 여러 상태를 저장할 수 있다.

## 비트 하나에 상태 하나

원소 `0, 1, 2, 3` 중 `0, 2, 3`을 골랐다면 각 원소 번호의 비트를 1로 둔다.

| 원소 번호 | 3 | 2 | 1 | 0 |
|---|---:|---:|---:|---:|
| 선택 여부 | 1 | 1 | 0 | 1 |

이 집합의 마스크는 13이다. 원소 i가 들어 있는지 확인하려면 `mask & (1 << i)`를 계산한다. 결과가 0이면 없고, 0이 아니면 있다.

## AND·OR·XOR

아래에서 `a = 1100`, `b = 1010`으로 둔다.

| 연산 | 결과 | 자리별 규칙 |
|---|---|---|
| `a & b` | `1000` | 둘 다 1이면 1 |
| `a \| b` | `1110` | 하나라도 1이면 1 |
| `a ^ b` | `0110` | 두 비트가 다르면 1 |

XOR는 같은 값을 두 번 적용하면 원래 값으로 돌아온다. $$x\oplus k\oplus k=x$$이므로 비트 토글이나 누적 XOR 문제에서 유용하다.

```python
mask = 0
mask |= 1 << 2       # 원소 2 추가: 0100
mask |= 1 << 0       # 원소 0 추가: 0101
present = bool(mask & (1 << 2))
mask &= ~(1 << 2)    # 원소 2 삭제: 0001
mask ^= 1 << 3       # 원소 3 토글: 1001
```

## 유효한 비트 수 정하기

Python의 `~x`는 $$-x-1$$이다. 따라서 4비트 `0101`을 뒤집고 싶다고 `~5`만 계산하면 -6이 나온다. 하위 n비트만 쓸 때는 전체 마스크와 AND를 적용한다.

```python
n = 4
full = (1 << n) - 1
complement = (~5) & full
assert complement == 10  # 1010
```

C++의 고정 폭 정수에서는 비트 폭과 부호를 확인해야 한다. `1ULL << i`도 i가 64 이상이면 사용할 수 없다. 음수의 시프트나 부호 있는 정수의 넘침에 의존하지 않도록 상태 마스크는 보통 부호 없는 정수로 관리한다.

## 가장 낮은 1비트

`x & -x`는 가장 낮은 1비트 하나만 남긴다. 예를 들어 `x = 12 = 1100`이면 결과는 `0100 = 4`다. `x & (x-1)`은 가장 낮은 1비트를 지운다.

```python
def selected_indices(mask):
    if mask < 0:
        raise ValueError('mask must be nonnegative')
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask &= mask - 1

assert list(selected_indices(13)) == [0, 2, 3]
```

반복 횟수는 켜진 비트의 수다. 그 수만 필요하면 Python의 `int.bit_count()`를 사용한다.

## 부분 마스크 순회

마스크 `1011`의 부분집합은 이 마스크에서 켜진 자리만 선택해서 만든다. 다음 식으로 0까지 방문할 수 있다.

```python
def submasks(mask):
    if mask < 0:
        raise ValueError('mask must be nonnegative')
    sub = mask
    while True:
        yield sub
        if sub == 0:
            break
        sub = (sub - 1) & mask

assert list(submasks(11)) == [11, 10, 9, 8, 3, 2, 1, 0]
```

켜진 비트가 k개면 부분 마스크는 $$2^k$$개다. n비트의 모든 마스크에 대해 그 부분 마스크까지 순회하면 총 $$3^n$$번이다. 각 원소가 ‘전체 마스크에도 없음’, ‘전체 마스크에만 있음’, ‘부분 마스크에도 있음’ 중 하나에 들어가기 때문이다.

여기서의 연산 시간 설명은 한 비트마스크가 기계어 정수 한 개에 들어갈 때를 기준으로 한다. Python의 큰 정수는 필요한 워드 수에 따라 연산 비용이 늘어난다. 마스크로 상태를 표현해도 $$2^n$$개의 상태 자체가 줄어드는 것은 아니므로 입력 크기를 먼저 확인해야 한다.
