---
title: "Hirschberg"
permalink: /study/algorithms/dynamic-programming/hirschberg/
date: 2026-12-06 00:00:02 +0900
last_modified_at: 2026-12-06
math: true
toc: true
toc_sticky: true
categories: ["알고리즘"]
tags: ["동적 계획법", "문자열", "분할 정복", "LCS"]
excerpt: "앞뒤에서 계산한 DP 행으로 최적 경로의 분할점을 찾는다. ACAYKP와 CAPCAK의 분할 예제, 구간 기반 구현, 시간·공간 복잡도와 Needleman–Wunsch의 관계를 설명한다."
---

[일반 LCS DP](/study/algorithms/dynamic-programming/lcs/) · [Needleman–Wunsch](/study/algorithms/dynamic-programming/needleman-wunsch/) · [LCS 7 풀이](/study/algorithms/dynamic-programming/ruby/boj-18440/)

LCS 길이는 DP 한 행만으로 구할 수 있다. 하지만 문자열까지 복원하려고 하면, 이미 덮어쓴 이전 행의 값들이 필요해진다. 전체 표를 남기면 역추적이 간단해지는 대신 메모리를 `O(mn)`만큼 사용한다.

**Hirschberg는 최적 경로가 지나는 중간 지점을 찾아 문제를 나누고, 양쪽에서 복원한 문자열을 이어 붙인다.** 중간 지점을 찾는 데 앞쪽 DP 행과 뒤쪽 DP 행만 사용하므로, 전체 표를 보관할 필요가 없다. 이 방법의 원래 LCS 알고리즘은 [Hirschberg의 1975년 논문](https://ics.uci.edu/~dhirschb/pubs/p341-hirschberg.pdf)에 제시되어 있다.

## 전체 경로 대신 중간 지점 찾기

LCS DP를 격자 위의 경로로 생각해 보자. 가로와 세로 이동은 한쪽 문자를 넘기는 선택이고, 같은 문자를 만났을 때의 대각선 이동은 문자 하나를 답에 추가하는 선택이다.

시작점 `(0,0)`에서 끝점 `(m,n)`으로 가는 최적 경로를 전부 기억하는 대신, **A의 절반을 처리했을 때 B를 어디까지 처리했는지** 찾는다. A의 중간을 `mid`라고 하면 그 지점은 `(mid,j)` 형태다.

```text
A = A_left | A_right
B = B_left | B_right
           j
```

A를 자르는 위치는 가운데로 고정한다. B는 같은 길이로 자르면 안 된다. A의 앞 절반과 잘 맞는 문자들이 B의 앞쪽에 몰려 있을 수도, 뒤쪽까지 퍼져 있을 수도 있기 때문이다. B의 가능한 경계 `j = 0..n`을 모두 비교한다.

## 앞쪽 DP와 뒤쪽 DP의 의미

앞쪽에서는 다음 배열을 구한다.

```text
left[j] = LCS 길이(A_left, B의 앞 j글자)
```

일반 LCS DP의 마지막 행을 구하면 바로 이 배열이 된다. 뒤쪽에서도 각 접미사에 대한 길이가 필요하다. A의 뒤 절반과 B를 모두 뒤집어 읽으면, 접미사 비교를 접두사 비교로 바꿀 수 있다.

```text
right[k] = LCS 길이(reverse(A_right), reverse(B)의 앞 k글자)
         = LCS 길이(A_right, B의 뒤 k글자)
```

공통 부분 수열의 문자 순서를 함께 뒤집으면 뒤집힌 두 문자열에서도 공통 부분 수열이 된다. 따라서 두 문자열을 모두 뒤집어도 LCS 길이는 같다.

B를 앞 j글자와 나머지로 나누면 뒤쪽 길이는 `n-j`다. 두 부분 문제의 최적 길이 합은 다음과 같다.

$$
score(j) = left[j] + right[n-j]
$$

역방향 배열의 인덱스는 **뒤에서부터 사용한 글자 수**다. `right[j]`를 그대로 더하면 B의 서로 맞지 않는 구간을 합칠 수 있다. 길이 n인 구간을 정확히 분할하도록 `n-j`를 사용해야 한다.

## 합이 최대인 경계가 정답을 보존하는 이유

먼저 어떤 j를 고르더라도, 왼쪽 문제의 LCS와 오른쪽 문제의 LCS를 이어 붙이면 원래 두 문자열의 공통 부분 수열이 된다. 양쪽 구간이 겹치지 않고 앞뒤 순서가 맞기 때문이다. 따라서 이 합은 원래 LCS 길이를 넘을 수 없다.

반대로 원래 문자열의 최적 LCS 하나를 생각해 보자. 그 수열에서 A의 앞 절반에 속하는 문자와 뒤 절반에 속하는 문자를 나눌 수 있다. 이 문자들이 대응하는 B의 위치도 순서대로 놓인다. 그러므로 앞쪽 문자들이 사용한 위치와 뒤쪽 문자들이 사용한 위치 사이에 경계 j를 잡을 수 있다.

그 j에서 왼쪽과 오른쪽의 최적 길이를 더하면, 방금 나눈 최적 LCS의 길이 이상이 된다. 앞서 어떤 j의 합도 전체 최적 길이를 넘지 못한다고 했으므로, 이 j의 합은 전체 최적 길이와 같다.

결국 모든 경계를 비교해 최대 합을 고르면 최적 길이가 유지된다. 동점인 경계가 여러 개라면 어느 하나를 골라도 된다. 복원되는 문자열은 달라질 수 있다.

## ACAYKP와 CAPCAK의 첫 분할

A를 가운데에서 `ACA | YKP`로 나눈다. B는 `CAPCAK`다. 앞쪽 DP는 `ACA`와 B의 모든 접두사를 비교한다.

```text
left = [0, 1, 2, 2, 2, 3, 3]
```

뒤쪽에서는 `YKP`를 뒤집은 `PKY`, B를 뒤집은 `KACPAC`을 비교한다. 이 두 문자열에서 함께 사용할 수 있는 문자는 K나 P이고, 두 문자의 순서가 반대여서 함께 고를 수 없다.

```text
right = [0, 1, 1, 1, 1, 1, 1]
```

이제 B의 앞쪽에 배정할 글자 수 j를 바꾸며 합을 계산한다.

| j | B의 분할 | left[j] | right[6-j] | 합 |
| --- | --- | --- | --- | --- |
| 0 | ∅ / CAPCAK | 0 | 1 | 1 |
| 1 | C / APCAK | 1 | 1 | 2 |
| 2 | CA / PCAK | 2 | 1 | 3 |
| 3 | CAP / CAK | 2 | 1 | 3 |
| 4 | CAPC / AK | 2 | 1 | 3 |
| 5 | CAPCA / K | 3 | 1 | 4 |
| 6 | CAPCAK / ∅ | 3 | 0 | 3 |

최대 합 4를 만드는 경계는 j=5다.

```text
LCS(ACAYKP, CAPCAK)
    = LCS(ACA, CAPCA) + LCS(YKP, K)
    = ACA + K
    = ACAK
```

`ACA`와 `CAPCA`에서도 같은 과정을 반복한다. A 쪽을 `A | CA`로 자르면 B는 `CA | PCA`로 나눌 수 있고, 왼쪽에서 A, 오른쪽에서 CA를 얻는다. 재귀가 끝나면서 이 문자들이 원래 순서대로 모인다.

### 경로와 재귀 구간으로 보기

![ACAYKP와 CAPCAK의 최적 정렬 경로와 Hirschberg 분할점](/assets/images/algorithms/hirschberg/lcs-recursive-alignment-path.png)

가로축은 B에서 처리한 글자 수 j, 세로축은 A에서 처리한 글자 수 i다. 좌표는 `(i, j)` 순서로 적었다. 각 문자는 그 문자를 소비하는 한 칸에 대응하고, 격자의 꼭짓점은 해당 글자 수를 처리한 상태를 나타낸다.

굵은 선은 복원한 최적 경로 하나다. 오른쪽으로 이동하면 B의 문자를 넘기고, 아래로 이동하면 A의 문자를 넘긴다. 초록색 대각선에서는 같은 문자를 양쪽에서 하나씩 사용한다. 경로를 따라 대각선의 문자를 읽으면 `A → C → A → K`가 된다.

- **주황색 점 `(3, 5)`**: 첫 분할점이다. A의 앞 3글자 `ACA`와 B의 앞 5글자 `CAPCA`를 왼쪽 문제로, 나머지 `YKP`와 `K`를 오른쪽 문제로 보낸다. 그림에서는 왼쪽 문제가 왼쪽 위 사각형, 오른쪽 문제가 오른쪽 아래 사각형에 놓인다.
- **파란색 점 `(1, 2)`와 `(2, 4)`**: 왼쪽 위 문제를 다시 나누면서 찾는 분할점이다. 점선은 각 부분 문제의 분할 경계를 나타낸다. 오른쪽 아래 문제는 B가 한 글자여서 바로 기저 조건으로 처리한다.
- **색칠된 사각형**: 재귀로 남는 구간이다. 왼쪽 위에서는 더 작은 구간을 진한 파란색으로 겹쳐 표시했고, 오른쪽 아래 구간은 연두색으로 표시했다.

실제 계산에서는 주황색 분할점을 먼저 찾고, 두 부분 문제에서 같은 과정을 반복해 경로를 완성한다. 각 단계에서 앞뒤 DP 행을 구할 때는 현재 사각형 전체를 계산한다. 경계를 정한 다음에야 두 자식 사각형으로 범위를 줄인다. 그래서 회색 영역도 첫 DP 계산에는 포함되지만, 첫 분할 이후의 재귀에서는 다시 계산하지 않는다.

## 재귀를 멈추는 조건

한쪽 문자열이 비면 결과도 빈 문자열이다. 한쪽이 한 글자라면 다른 구간 안에 그 문자가 있는지 확인하면 된다. 있다면 그 문자 하나, 없다면 빈 문자열을 반환한다.

두 구간의 길이가 모두 2 이상일 때만 분할한다. 양쪽 중 어느 쪽이 한 글자가 되어도 바로 처리하면, 짧은 한 글자 구간을 대상으로 불필요하게 재귀를 이어 가지 않을 수 있다.

아래 구현은 반환 문자열들을 매번 이어 붙이는 대신, 왼쪽 재귀를 먼저 방문하면서 결과 리스트에 문자를 추가한다. 최종 문자열은 마지막에 한 번 합친다.

## 구간으로 구현하기

재귀마다 문자열을 잘라 복사하면 공간 사용량에 복사본이 추가된다. 원본 문자열은 그대로 두고 `[시작, 끝)` 인덱스로 구간을 전달한다. 역방향 DP도 실제로 문자열을 뒤집어 만들지 않고 끝에서부터 읽는다.

```python
def lcs_range_row(a, b, al, ar, bl, br, reverse=False):
    n = br - bl
    dp = [0] * (n + 1)
    indices = range(ar - 1, al - 1, -1) if reverse else range(al, ar)

    for i in indices:
        diagonal = 0
        for j in range(1, n + 1):
            bj = br - j if reverse else bl + j - 1
            above = dp[j]
            if a[i] == b[bj]:
                dp[j] = diagonal + 1
            else:
                dp[j] = max(above, dp[j - 1])
            diagonal = above
    return dp


def hirschberg(a, b):
    # DP 행의 너비를 더 짧은 문자열에 맞춘다.
    if len(a) < len(b):
        a, b = b, a
    answer = []

    def solve(al, ar, bl, br):
        m, n = ar - al, br - bl
        if m == 0 or n == 0:
            return
        if m == 1:
            if any(a[al] == b[j] for j in range(bl, br)):
                answer.append(a[al])
            return
        if n == 1:
            if any(a[i] == b[bl] for i in range(al, ar)):
                answer.append(b[bl])
            return

        mid = (al + ar) // 2
        left = lcs_range_row(a, b, al, mid, bl, br)
        right = lcs_range_row(a, b, mid, ar, bl, br, reverse=True)
        offset = max(range(n + 1), key=lambda j: left[j] + right[n - j])
        split = bl + offset

        # 자식 문제로 내려가기 전에 부모의 DP 배열을 해제한다.
        del left, right
        solve(al, mid, bl, split)
        solve(mid, ar, split, br)

    solve(0, len(a), 0, len(b))
    return "".join(answer)


print(hirschberg("ACAYKP", "CAPCAK"))  # ACAK
```

`offset`은 현재 B 구간의 시작에서 몇 글자를 앞쪽에 줄지 나타낸다. 실제 원본의 분할 인덱스는 `bl + offset`이다. Python의 `max`는 동점이면 먼저 나온 값을 유지하므로 이 코드는 가장 작은 분할 위치를 선택한다.

`lcs_range_row`의 역방향 결과도 인덱스 0이 빈 접미사의 길이다. 이 규칙을 유지해야 `right[n-j]`가 자연스럽게 맞아떨어진다. 두 구간 모두 뒤집어 읽어야 하며, 한쪽만 뒤집으면 다른 문제를 계산하게 된다.

## 부모의 DP 행을 언제 해제하는가

분할 위치가 정해지면 `left`, `right`는 더 이상 필요하지 않다. 그런데 이 배열을 지역 변수로 남겨 둔 채 재귀 호출하면, 자식이 처리되는 동안 부모 배열도 살아 있다.

B의 대부분이 한쪽 자식으로 넘어가는 분할이 반복되면, 비슷한 너비의 배열이 여러 재귀 단계에 쌓일 수 있다. 선형 공간이라는 설명을 구현에서도 지키려면 **재귀 전에 배열 저장 공간을 반환**해야 한다.

위 Python 코드에서는 두 배열을 `del`로 해제한다. C++에서는 분할 위치를 구하는 부분을 별도 블록으로 묶어 두 `vector`의 소멸자가 재귀 호출 전에 실행되게 할 수 있다. `vector.clear()`는 원소 수만 줄이고 capacity를 유지하므로, 그것만으로 저장 공간이 반환된다고 보면 안 된다.

```cpp
int split;
{
    vector<int> left = get_forward_row(/* ... */);
    vector<int> right = get_backward_row(/* ... */);
    split = choose_split(left, right);
} // 두 vector가 소멸한다.

solve_left(split);
solve_right(split);
```

이 C++ 코드는 저장 공간의 수명을 보여주기 위한 구조 예시다. `get_forward_row`, `get_backward_row`, `choose_split`에는 각 구현에 맞는 구간과 길이를 전달해야 한다.

## 시간 복잡도가 O(mn)인 이유

현재 문제의 크기가 m×n이라면, 앞쪽과 뒤쪽 DP 계산을 합쳐 `O(mn)` 시간이 든다. 재귀를 사용하므로 여기에 무조건 `log m`을 곱하기보다는, 다음 단계에서 계산하는 표의 총넓이를 봐야 한다.

m이 짝수이고 B의 분할 위치가 j라면 두 자식 표의 넓이 합은 다음과 같다.

$$
\frac{m}{2}j + \frac{m}{2}(n-j) = \frac{mn}{2}
$$

다음 단계에서도 총넓이가 줄어들기 때문에 전체 비용은 `mn + mn/2 + mn/4 + ...` 형태로 묶인다. m이 홀수여도 반올림에 따른 상수 차이만 생기며, 두 길이가 2 이상인 내부 문제에서 자식 총넓이는 부모의 일정 비율 이하로 줄어든다. 한 글자 구간은 선형 탐색으로 끝낸다. 따라서 두 입력이 비어 있지 않을 때 전체 시간은 `O(mn)`이다.

DP 행의 저장 공간은 더 짧은 문자열 길이만큼인 `O(min(m,n))`이다. 위 구현은 A를 절반씩 나누므로 재귀 스택에 `O(log(max(m,n)+1))` 공간을 사용하고, 복원 결과에 LCS 길이만큼 공간을 사용한다. 부모 행을 해제한 상태라면 이 배열들이 재귀 깊이만큼 중복해서 남지 않는다.

## Needleman–Wunsch와 연결하기

[Needleman–Wunsch](/study/algorithms/dynamic-programming/needleman-wunsch/)는 문자 일치·불일치·gap의 점수를 합해 최적 전역 정렬을 구한다. Hirschberg의 중간 지점 찾기는 이 점수 DP에도 적용할 수 있다.

현재 A 구간을 절반으로 나누고, 앞쪽 정렬 점수 `left[j]`와 뒤쪽 정렬 점수 `right[n-j]`를 더한다. gap 한 글자당 점수가 일정하면 두 경로를 이어 붙였을 때 점수도 그대로 합해진다. 따라서 최대 합의 경계로 나누는 논리를 사용할 수 있다.

다만 LCS 구현에서 점화식만 교체하면 끝나는 것은 아니다.

| 부분 | LCS 복원 | 전역 정렬 복원 |
| --- | --- | --- |
| 첫 행·첫 열 | 0 | 누적 gap 점수 |
| 대각선 | 같은 문자에서 길이 +1 | 일치 또는 불일치 점수 |
| 빈 구간 | 빈 결과 | 다른 구간의 모든 문자와 gap 대응 |
| 한 글자 구간 | 포함 여부 검사 | 작은 정렬 DP로 최적 정렬 복원 |
| 출력 | 공통 부분 수열 하나 | gap을 포함한 두 문자열 |

전역 정렬에서 한쪽이 한 글자라면, 위에서 본 Needleman–Wunsch로 그 작은 표를 만들어 역추적하면 된다. 표의 한 변이 1이므로 이 기저 문제는 해당 구간 길이에 비례하는 공간과 시간으로 처리할 수 있다.

위 Python 코드는 LCS 전용이다. Needleman–Wunsch를 먼저 읽으면 각 이동에 점수를 더하는 방식이 보이고, Hirschberg를 읽으면 그 점수 표를 전부 저장하지 않고도 경로를 복원하는 방법이 연결된다. 일반 점수 체계로 확장할 때는 정방향과 역방향에서 같은 점수 규칙을 사용해야 한다. gap 시작·연장 비용이 다른 모델은 분할 경계의 상태도 함께 다뤄야 한다.

## 비트셋 LCS와 결합하기

Hirschberg가 분할점을 선택할 때 필요한 것은 B의 **모든 접두사에 대한 최적 길이 배열**이다. 이 배열을 얻을 수 있다면 내부에서 길이를 계산하는 방법을 바꿀 수 있다.

[18440. LCS 7 풀이](/study/algorithms/dynamic-programming/ruby/boj-18440/)에서는 일반 DP 대신 비트 연산으로 행을 갱신한다. 인접한 DP 값의 차이를 한 비트에 넣고, 마지막 비트열의 누적합으로 길이 배열을 복원한다. 그 배열을 `left`, `right` 자리에 넣으면 같은 분할 과정을 적용할 수 있다.

비트 DP의 전체 1 개수만 반환하면 최종 길이 하나만 얻는다. 분할점마다 길이를 비교하려면 누적합 배열까지 필요하다. 길이 계산, DP 행 복원, 문자열 복원을 구분해서 구현하면 두 알고리즘이 만나는 지점을 확인하기 쉽다.
