---
title: "Needleman–Wunsch"
permalink: /study/algorithms/dynamic-programming/needleman-wunsch/
date: 2026-12-06 00:00:01 +0900
last_modified_at: 2026-12-06
math: true
toc: true
toc_sticky: true
categories: ["알고리즘"]
tags: ["동적 계획법", "문자열", "LCS"]
excerpt: "문자 일치, 불일치, gap에 점수를 부여해 전역 정렬을 구한다. 경계 초기화와 역추적을 살펴보고 LCS, Hirschberg와 어떻게 연결되는지 정리한다."
---

[일반 LCS DP](/study/algorithms/dynamic-programming/lcs/) · [Hirschberg](/study/algorithms/dynamic-programming/hirschberg/)

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

- [Dynamic Programming](/study/algorithms/dynamic-programming/): 부분 문제의 결과를 저장해 중복 계산을 줄이는 설계 원리
- [LCS](/study/algorithms/dynamic-programming/lcs/): 두 문자열의 최장 공통 부분 수열을 구하는 기본 DP 점화식
</div>

LCS에서는 두 문자열에서 같은 문자를 골라 최대한 길게 이어 붙인다. 이때 고르지 않은 문자들은 결과에서 빠진다. 문자열의 차이까지 보고 싶다면, 두 문자열 전체를 나란히 놓고 어느 문자끼리 대응하는지 표시할 수 있다.

```text
A = ACAYKP
B = CAPCAK

- A - C A Y K P
C A P C A - K -
```

`-`는 **gap**으로, 해당 열에 대응할 문자가 없다는 표시다. 각 줄에서 gap을 지우면 원래 문자열이 나온다. 원래 문자의 순서와 개수는 그대로 두고, gap을 넣는 위치를 선택해 두 줄의 길이를 맞춘 것이다.

Needleman–Wunsch는 이런 **전역 정렬(global alignment)** 중 점수의 합이 가장 큰 정렬을 구한다. 여기서는 문자 한 개에 대응하는 gap마다 같은 점수를 주는 선형 gap 모델을 다룬다. 전역 정렬과 점화식의 배경은 [Cambridge의 Bioinformatics 강의 자료](https://www.cl.cam.ac.uk/teaching/2425/Bioinfo/materials.html)에서도 확인할 수 있다.

## 일치·불일치·gap 점수

같은 문자를 나란히 놓으면 보상을 주고, 다른 문자를 놓거나 gap을 넣으면 감점을 줄 수 있다. 예제로 다음 점수를 사용한다.

| 한 열의 구성 | 점수 |
| --- | --- |
| 같은 문자 두 개 | +2 |
| 다른 문자 두 개 | -1 |
| 문자 하나와 gap | -2 |

gap끼리만 놓는 열은 허용하지 않는다. 그 열을 제거해도 어떤 입력 문자도 사라지지 않기 때문이다.

예를 들어 `AC`와 `AGC`는 다음처럼 정렬할 수 있다.

```text
A - C
A G C
2 -2 2  → 총점 2
```

위 점수에서 최적 정렬은 같은 문자만 최대한 많이 고른 결과와 달라질 수 있다. 불일치 한 번의 비용은 -1이고, 두 문자를 각각 gap에 대응시키면 -4다. 따라서 같은 문자가 아닌 두 글자도 나란히 두는 편이 유리한 경우가 생긴다. 점수 설정이 어떤 차이를 감수할지 결정한다.

## 전역 정렬 DP 점화식

`F[i][j]`를 A의 앞 i글자와 B의 앞 j글자를 **모두 사용해 정렬했을 때의 최대 점수**로 둔다. 마지막 열을 어떻게 만드는지에 따라 세 경우로 나뉜다.

| 이동 | 마지막 열 | 더하는 점수 |
| --- | --- | --- |
| (i-1, j-1) → (i, j) | A[i-1]과 B[j-1] | 두 문자의 일치·불일치 점수 |
| (i-1, j) → (i, j) | A[i-1]과 gap | gap 점수 |
| (i, j-1) → (i, j) | gap과 B[j-1] | gap 점수 |

문자 쌍의 점수를 `s(a,b)`, gap 한 개의 점수를 g라고 쓰면 점화식은 다음과 같다.

$$
F[i][j] = \max\begin{cases}
F[i-1][j-1] + s(A[i-1], B[j-1]) \\
F[i-1][j] + g \\
F[i][j-1] + g
\end{cases}
$$

모든 정렬의 마지막 열은 이 셋 중 하나다. 마지막 열을 떼어 낸 나머지 정렬도 해당 접두사의 최적 정렬이어야 한다. 더 좋은 정렬이 있다면 그 정렬로 바꾸고 마지막 열을 붙여 전체 점수를 높일 수 있기 때문이다.

## 경계 초기화와 누적 gap 비용

빈 문자열과 길이 i의 문자열을 정렬하려면 i글자를 모두 gap과 대응시켜야 한다. 따라서 경계에도 gap 점수가 누적된다.

$$
F[0][0] = 0,\qquad F[i][0] = ig,\qquad F[0][j] = jg
$$

gap 점수가 -2라면 첫 행과 첫 열은 `0, -2, -4, ...`다. 첫 행과 첫 열을 전부 0으로 두면 맨 앞 문자들을 공짜로 건너뛰는 경로가 생긴다. 이 글에서 구하는 전역 정렬의 점수와 달라진다.

최종 답도 `F[m][n]`에서 읽는다. 양쪽 문자열을 끝까지 사용한 상태이기 때문이다. 중간의 가장 큰 칸에서 답을 읽으면 어느 접두사까지만 정렬한 점수를 얻는다.

## AC / AGC 정렬 예제

앞서 정한 일치 +2, 불일치 -1, gap -2를 적용하면 다음 표가 나온다.

| A의 접두사 / B의 접두사 | ∅ | A | AG | AGC |
| --- | --- | --- | --- | --- |
| ∅ | 0 | -2 | -4 | -6 |
| A | -2 | 2 | 0 | -2 |
| AC | -4 | 0 | 1 | 2 |

`F[1][2]`는 `A`와 `AG`의 정렬 점수다. 세 후보를 비교해 보자.

- 대각선: `F[0][1] - 1 = -3`. 마지막 열에 A와 G를 놓는다.
- 위쪽: `F[0][2] - 2 = -6`. A를 gap과 대응시킨다.
- 왼쪽: `F[1][1] - 2 = 0`. A끼리 맞춘 뒤 G를 gap과 대응시킨다.

따라서 이 칸은 0이다. 마지막 `F[2][3]`에서는 C끼리 일치하므로 `F[1][2] + 2 = 2`를 얻는다. 이를 역추적하면 `A-C / AGC`가 나온다.

## 역추적을 통한 정렬 복원

오른쪽 아래에서 시작해 현재 점수를 만들 수 있는 이전 칸으로 이동한다. LCS와 달리, 대각선 이동에서도 다른 문자 두 개가 나올 수 있다. **문자가 같다는 조건 대신 점화식의 점수가 일치하는지** 검사해야 한다.

위쪽으로 이동하면 A의 문자와 gap을, 왼쪽으로 이동하면 gap과 B의 문자를 기록한다. i나 j가 먼저 0이 되어도 나머지 문자를 모두 gap과 대응시켜야 하므로 둘 다 0이 될 때까지 진행한다.

```python
def needleman_wunsch(a, b, match=2, mismatch=-1, gap=-2):
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        dp[i][0] = i * gap
    for j in range(1, n + 1):
        dp[0][j] = j * gap

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            score = match if a[i - 1] == b[j - 1] else mismatch
            dp[i][j] = max(
                dp[i - 1][j - 1] + score,
                dp[i - 1][j] + gap,
                dp[i][j - 1] + gap,
            )

    i, j = m, n
    aligned_a, aligned_b = [], []
    while i > 0 or j > 0:
        score = (match if a[i - 1] == b[j - 1] else mismatch) if i and j else 0
        if i and j and dp[i][j] == dp[i - 1][j - 1] + score:
            aligned_a.append(a[i - 1])
            aligned_b.append(b[j - 1])
            i -= 1
            j -= 1
        elif i and dp[i][j] == dp[i - 1][j] + gap:
            aligned_a.append(a[i - 1])
            aligned_b.append("-")
            i -= 1
        else:
            aligned_a.append("-")
            aligned_b.append(b[j - 1])
            j -= 1

    return dp[m][n], "".join(reversed(aligned_a)), "".join(reversed(aligned_b))


print(needleman_wunsch("AC", "AGC"))
# (2, 'A-C', 'AGC')
```

코드는 입력 문자열에 `-`가 없다고 가정한다. 동점이면 대각선, 위쪽, 왼쪽 순으로 선택한다. 최적 정렬이 여러 개라면 이 우선순위에 따라 출력이 달라질 수 있다.

DP 표를 채우는 데 `O(mn)` 시간과 공간을 쓴다. 역추적은 한 번 움직일 때 적어도 한 문자를 소비하므로 `O(m+n)` 시간이며, 정렬 결과의 길이도 최대 `m+n`이다.

## LCS와 동치인 점수 설정

점수를 다음처럼 바꾸면 최대 정렬 점수가 LCS 길이와 같아진다.

- 일치: +1
- 불일치: -1
- gap: 0

불일치한 두 문자를 한 열에 놓으면 -1을 얻는다. 이 열을 `문자/gap`, `gap/문자` 두 열로 나누면 점수가 0이 된다. 따라서 최적 정렬에서는 불일치를 사용할 필요가 없다. 양쪽에 같은 문자를 놓은 열만 점수에 기여한다.

어떤 공통 부분 수열을 골라도 나머지 문자를 gap으로 처리해 같은 길이의 점수를 만들 수 있다. 반대로 정렬에서 일치한 열을 읽으면 두 입력의 공통 부분 수열이 나온다. 두 방향이 모두 성립하므로 최적 점수와 LCS 길이가 같다.

```python
score, top, bottom = needleman_wunsch(
    "ACAYKP", "CAPCAK", match=1, mismatch=-1, gap=0
)
answer = "".join(x for x, y in zip(top, bottom) if x == y and x != "-")
print(score, answer)  # 4 ACAK
```

이 설정에서 앞의 8열 정렬은 네 번의 일치로 총점 4를 얻는다. 일반 LCS 점화식은 이 구조를 길이 계산에 맞춰 간단하게 쓴 형태로 이해할 수 있다.

## Hirschberg의 선형 공간 복원

점수만 구할 때는 이전 행과 현재 행만 필요하다. Hirschberg는 이 성질을 이용해 A의 앞 절반과 B의 모든 접두사에 대한 점수, A의 뒤 절반과 B의 모든 접미사에 대한 점수를 계산한다.

두 점수의 합이 최대인 B의 경계를 찾으면, 최적 정렬을 그 지점에서 나눌 수 있다. 전체 점수 표를 보관하는 대신 나뉜 두 부분의 정렬을 다시 구한다. [Hirschberg 글](/study/algorithms/dynamic-programming/hirschberg/)에서는 먼저 LCS로 이 분할을 구현하고, 전역 정렬로 확장할 때 달라지는 부분을 설명한다.

## Affine gap의 시작·연장 비용

지금까지는 gap k개의 점수가 `k × g`였다. 연속된 gap 하나를 여는 비용과 이어 붙이는 비용을 나누려면, 예를 들어 길이 k인 gap의 점수를 `open + (k-1) × extend`로 정의할 수 있다. 이를 affine gap 모델이라고 한다.

이때는 현재 경로가 문자끼리 대응시키는 중인지, A 쪽 gap을 이어 가는 중인지, B 쪽 gap을 이어 가는 중인지 구분해야 한다. 보통 상태를 세 개로 나눠 계산한다. Hirschberg 방식으로 복원할 때도 경계에서 이어지는 gap 상태를 함께 고려해야 같은 gap의 시작 비용을 두 번 계산하지 않는다.

따라서 이 글의 단일 배열 점화식과 [Hirschberg의 기본 구현](/study/algorithms/dynamic-programming/hirschberg/)은 gap 한 글자당 비용이 일정한 경우를 기준으로 읽으면 된다. affine gap의 상태 분리는 [Cambridge 강의의 관련 자료](https://www.cl.cam.ac.uk/teaching/2425/Bioinfo/materials.html)에서 이어서 살펴볼 수 있다.
