---
title: "비트셋 LCS 최적화"
permalink: /study/algorithms/dynamic-programming/bitset-lcs/
date: 2026-12-06 00:00:03 +0900
last_modified_at: 2026-12-06
math: true
toc: true
toc_sticky: true
categories: ["알고리즘"]
tags: ["동적 계획법", "문자열", "비트마스킹", "LCS"]
excerpt: "ACAYKP와 CAPCAK의 그림으로 DP 행을 비트셋에 담는 과정을 살펴본다. 뺄셈으로 증가 위치를 고르는 원리, 64비트 경계의 carry·borrow, 접두사 길이 배열 복원까지 설명한다."
---

[일반 LCS DP](/study/algorithms/dynamic-programming/lcs/) · [Hirschberg](/study/algorithms/dynamic-programming/hirschberg/) · [LCS 7 풀이](/study/algorithms/dynamic-programming/ruby/boj-18440/)

<div class="notice--info" markdown="1">
**먼저 읽으면 좋은 글**

- [LCS](/study/algorithms/dynamic-programming/lcs/): 두 문자열의 최장 공통 부분 수열을 구하는 기본 DP 점화식
- [Bitmask](/study/algorithms/search/bitmask/): 정수 비트로 집합 상태와 부분집합을 압축 표현하는 기법
</div>

일반 LCS DP는 한 행을 갱신할 때 두 번째 문자열의 모든 칸을 순회한다. 이 행에서 이웃한 값의 차이는 항상 0 또는 1이다. 차이만 비트에 저장하면 64개 위치를 한 워드에 담고, 비트 연산으로 여러 칸을 함께 갱신할 수 있다.

`A = ACAYKP`, `B = CAPCAK`를 예제로 사용한다. A를 한 글자씩 처리하면서 B의 각 접두사와 만들 수 있는 LCS 길이를 관리한다. [일반 LCS DP](/study/algorithms/dynamic-programming/lcs/)의 접두사 상태와 같은 정보를 압축하는 과정이다.

그림에서는 문자열과 비트의 위치를 맞추기 위해 **가장 왼쪽을 bit 0**으로 두었다. 일반적인 이진수 표기와 방향이 반대다. 따라서 `S << 1`은 그림에서 오른쪽으로 한 칸 이동하며, 뺄셈의 빌림도 오른쪽으로 전달된다.

## DP 행의 차분 비트셋

![DP 행을 비트열로 압축하는 과정](/assets/images/algorithms/bit-parallel-lcs/01-dp-row-to-bits.png)

`dp[j]`를 현재까지 처리한 첫 번째 문자열과 `CAPCAK`의 앞 `j`글자 사이의 LCS 길이라고 하자. `ACA`까지 처리했다면 DP 행은 다음과 같다.

```text
접두사:  빈 문자열  C  CA  CAP  CAPC  CAPCA  CAPCAK
DP:             0  1   2    2     2      3       3
```

두 번째 문자열의 접두사를 한 글자 늘리면 LCS 길이는 그대로이거나 1만큼 커진다. 따라서 인접한 DP 값의 차이는 항상 0 또는 1이다. 이 차이를 비트열 `S`에 저장한다.

```cpp
S[j] = dp[j + 1] - dp[j];
```

위 DP 행을 비트로 바꾸면 `1 1 0 0 1 0`이다. 왼쪽부터 누적해서 더하면 DP 값을 다시 얻을 수 있고, 전체 `1`의 개수는 현재 LCS 길이인 3이 된다. 이 성질을 이용하면 여러 DP 칸의 정보를 하나의 정수에 담아 처리할 수 있다.

## 문자 마스크와 비트셋 갱신

이제 `ACAY`까지 처리한 상태에서 `K`를 추가해 보자. `Y`는 `CAPCAK`에 없으므로 `ACAY`의 비트열은 `ACA`와 같은 `1 1 0 0 1 0`이다.

![K를 추가할 때의 비트 연산과 빌림](/assets/images/algorithms/bit-parallel-lcs/02-k-update-and-borrow.png)

`match[K]`(구현에서는 `match['K' - 'A']`) 는 두 번째 문자열에서 `K`가 있는 위치를 표시한다. `CAPCAK`의 마지막 글자만 `K`이므로 `0 0 0 0 0 1`이다.

`X = S | match[K]`에는 기존 DP의 증가 위치와 새 문자가 일치하는 위치가 함께 들어간다. 다음 DP 행에서 길이가 증가할 수 있는 후보들이다.

`Y = (S << 1) | 1`은 기존 증가 위치의 바로 다음 칸과 첫 번째 칸을 표시한다. 이 위치들은 각 길이에 대한 후보를 찾기 시작할 지점이다. 현재 `S`의 증가 위치는 bit 0, 1, 4이므로 시작점은 bit 0, 1, 2, 5가 된다.

이 예제에서 후보를 찾는 구간을 나누면 다음과 같다.

- bit 0: 길이 1에 도달할 첫 위치를 찾는다.
- bit 1: 길이 2에 도달할 첫 위치를 찾는다.
- bit 2~4: 길이 3에 도달할 첫 위치를 찾는다.
- bit 5: 길이 4에 도달할 첫 위치를 찾는다.

각 구간에는 이전 길이를 유지하는 후보와 새 문자를 이용하는 후보가 들어간다. 그중 가장 앞선 위치를 선택해야 다음 글자와 이어 붙일 여지가 커진다.

기존 길이 k에 대해서는 이전 증가 위치가 구간 끝의 후보로 남는다. 그보다 앞에서 새 문자와 일치하는 위치를 찾으면 길이 k에 더 일찍 도달할 수 있다. 마지막 증가 위치 뒤의 구간에서는 길이를 하나 더 늘릴 후보를 찾으며, 일치하는 문자가 없으면 새 증가 비트도 생기지 않는다.

### borrow를 이용한 증가 위치 선택

이진수에서 어떤 위치의 0으로부터 1을 빼면, 더 높은 비트에서 빌려 와야 한다. 그 과정에서 처음 만나는 1은 0으로 바뀌고, 사이의 0들은 1로 바뀐다.

`X - Y`는 이 성질을 이용한다. 각 시작점에서 1을 빼면 그 구간에서 처음 만나는 후보 비트가 1에서 0으로 바뀐다. 시작점 자체가 1이면 바로 0이 되므로 빌림 없이 선택된다.

그림에서는 bit 2에서 `0 - 1`을 계산하면서 빌림이 생긴다. bit 3도 0이므로 빌림이 이어지고, bit 4의 1에서 해결된다. 그 결과 bit 2와 3은 0에서 1로, bit 4는 1에서 0으로 바뀐다. 주황색 화살표는 이 빌림의 전달 방향이다.

`X ^ (X - Y)`는 뺄셈 전후로 값이 바뀐 위치를 표시한다. 여기에 `X`를 AND하면 원래 0이었던 위치는 제거되고, **원래 1이었다가 0으로 바뀐 후보**가 남는다.

새로운 `S`는 `1 1 0 0 1 1`이다. 누적합으로 복원한 DP는 `1 2 2 2 3 4`이며, `K`를 추가하면서 전체 LCS 길이가 3에서 4로 늘었다.

이 과정을 코드로 옮기면 다음과 같다.

```cpp
Bitset X = S | match[c - 'A'];
Bitset Y = S.shl1_or1();  // (S << 1) | 1
S = X & (X ^ (X - Y));
```

`X`가 1인 위치에서만 결과를 남기므로 마지막 식은 `X & ~(X - Y)`로 써도 같다. 아래 구현에서는 XOR와 AND를 사용한다.

## 접두사별 비트셋과 최종 LCS 길이

![접두사별 비트열과 LCS 예시](/assets/images/algorithms/bit-parallel-lcs/03-prefix-states-and-lcs.png)

첫 번째 문자열의 모든 글자에 같은 연산을 적용한다. `Y`를 처리할 때는 일치하는 문자가 없어 상태가 그대로 유지된다. `K`를 처리하면 길이가 4가 된다.

마지막 `P`를 처리할 때는 길이 3에 도달하는 위치가 두 번째 문자열의 다섯 번째 글자 `A`에서 세 번째 글자 `P`로 당겨진다. `ACAYKP`와 `CAP` 사이에서도 `CAP`라는 길이 3의 공통 부분 수열을 만들 수 있기 때문이다. 다만 전체 LCS 길이는 여전히 4다.

최종 비트열은 `1 1 1 0 0 1`이며, 1의 개수가 4이므로 정답 길이는 4다.

이때 1이 표시된 글자를 그대로 읽으면 `CAPK`가 되지만, 이는 첫 번째 문자열의 부분 수열이 아니다. 각 비트는 **서로 다른 접두사에서 LCS 길이가 증가하는 위치**를 나타내므로, 하나의 공통 부분 수열을 복원하려면 별도의 과정이 필요하다.

그림 아래의 `ACAK`는 복원할 수 있는 LCS 하나다. 문자열까지 필요하면 [Hirschberg](/study/algorithms/dynamic-programming/hirschberg/)로 앞쪽과 뒤쪽의 DP 행을 구해 분할 위치를 정한다. 비트셋에서 그 행을 꺼내는 방법은 뒤에서 다룬다.

## 다중 워드 비트셋

![여러 워드 사이의 carry와 borrow 전달](/assets/images/algorithms/bit-parallel-lcs/04-multiword-carry-and-borrow.png)

앞의 예제는 두 번째 문자열이 6글자라서 모든 상태가 `uint64_t` 하나에 들어간다. 알파벳 한 글자를 비트 하나로 나타내므로, 문자열이 64글자를 넘으면 여러 워드가 필요하다. 입력 문자열의 글자가 각각 1바이트라면 64바이트를 넘는 문자열에 해당한다. 비트열을 저장하는 `uint64_t` 하나의 크기는 64비트, 즉 8바이트다.

코드에서는 `vector<uint64_t>`에 `(n + 63) / 64`개의 워드를 할당한다. 예를 들어 130글자는 세 워드로 나뉜다.

| 워드 | 담당하는 문자 인덱스 |
| --- | --- |
| `bits[0]` | 0~63 |
| `bits[1]` | 64~127 |
| `bits[2]` | 128~129, 나머지 62비트는 여분 |

어떤 문자 위치 `j`의 비트는 `bits[j / 64]`의 `j % 64`번째 비트에 저장된다. 워드는 낮은 자리부터 배열에 들어간다.

그림의 값은 경계 전달을 보여주기 위한 별도의 연산 예시다. 각 상자는 64비트 값을 16진수로 나타낸다. `8000000000000000`은 그 워드의 bit 63만 1이라는 뜻이고, `FFFFFFFFFFFFFFFF`는 64비트가 모두 1이라는 뜻이다.

### AND, OR, XOR

이 세 연산은 같은 위치의 비트끼리만 계산한다. 따라서 같은 인덱스의 워드를 각각 연산하면 된다.

```cpp
res.bits[i] = bits[i] & other.bits[i];
res.bits[i] = bits[i] | other.bits[i];
res.bits[i] = bits[i] ^ other.bits[i];
```

### 시프트의 워드 간 carry 전달

`bits[0]`의 bit 63이 1이라고 하자. 전체 비트열을 왼쪽으로 한 칸 밀면 이 비트는 `bits[1]`의 bit 0으로 이동해야 한다. 워드를 개별적으로 시프트하면 이 비트가 사라지므로, 먼저 `carry`에 보관해서 다음 워드에 넣는다.

```cpp
uint64_t carry = 1;
for (size_t i = 0; i < bits.size(); ++i) {
    uint64_t new_carry = bits[i] >> 63;
    res.bits[i] = (bits[i] << 1) | carry;
    carry = new_carry;
}
```

`new_carry`는 현재 워드에서 빠져나가는 비트다. `carry`는 이전 워드에서 넘어온 비트이며, 현재 워드의 최하위 비트에 들어간다. 첫 번째 `carry`를 1로 시작하는 이유는 `(S << 1) | 1`의 마지막 `| 1`까지 함께 처리하기 위해서다. 이후 워드에는 앞 워드에서 넘어온 값만 넣는다.

### 뺄셈의 워드 간 borrow 전달

뺄셈도 낮은 워드부터 계산한다. 현재 워드에서 빼는 값이 더 크면 `borrow = 1`을 다음 워드로 전달한다.

```cpp
uint64_t borrow = 0;
for (size_t i = 0; i < bits.size(); ++i) {
    uint64_t a = bits[i];
    uint64_t b = other.bits[i];
    uint64_t diff = a - b - borrow;
    borrow = (a < b) || (borrow && a == b);
    res.bits[i] = diff;
}
```

그림에서는 낮은 워드부터 `X = [0, 0, 1]`, `Y = [1, 0, 0]`이다. 전체 수로 보면 `2^128 - 1`을 계산하는 예시다.

첫 워드는 `0 - 1`이므로 결과가 `2^64 - 1`로 감기고 빌림이 생긴다. 두 번째 워드도 전달된 빌림 때문에 `0 - 0 - 1`을 계산한다. 다시 모든 비트가 1이 되고, 빌림이 세 번째 워드까지 이어진다. 세 번째 워드는 `1 - 0 - 1 = 0`이 되어 빌림이 끝난다.

여기서 `a == b`여도 앞 워드에서 넘어온 빌림이 있으면 한 번 더 빌려야 한다. 코드의 `(borrow && a == b)`가 이 경우를 처리한다. `b + borrow`를 먼저 더해 비교하면 그 덧셈 자체가 넘칠 수 있으므로, 두 조건으로 나누어 판정한다.

이렇게 시프트의 carry와 뺄셈의 borrow를 연결하면 여러 워드가 하나의 긴 비트열처럼 동작한다. LCS 갱신식은 그대로 사용한다.

```cpp
Bitset X = S | match[c - 'A'];
Bitset Y = S.shl1_or1();
S = X & (X ^ (X - Y));
```

마지막 워드의 여분 비트는 `match`와 초기 `S`에서 0이다. 중간 뺄셈에서 그 비트들이 1이 될 수 있지만 마지막 `X & ...`에서 제거되므로, 이 코드의 갱신된 `S`에서는 계속 0으로 유지된다. DP를 복원할 때도 실제 문자열 길이까지만 읽는다.

## 비트 누적합을 이용한 DP 행 복원

길이만 필요하면 마지막 비트열에 있는 1을 모두 세면 된다. 각 워드에 `__builtin_popcountll`을 적용하고 결과를 합하면 최종 길이를 얻는다.

Hirschberg에 연결하려면 B의 모든 분할 위치를 비교해야 한다. 이때는 bit 0부터 누적해서 더해 접두사별 길이 배열을 복원한다.

```cpp
vector<int> dp(lenS2 + 1, 0);
for (int i = 0; i < lenS2; ++i) {
    dp[i + 1] = dp[i] + ((S.bits[i / 64] >> (i % 64)) & 1);
}
```

마지막 비트열 `1 1 1 0 0 1`에서는 `[0, 1, 2, 3, 3, 3, 4]`가 나온다. 맨 앞의 0은 빈 접두사의 길이다. 이 배열의 j번째 값이 A와 B의 앞 j글자 사이의 LCS 길이이므로, 일반 DP로 구한 마지막 행을 그대로 대체할 수 있다.

[Hirschberg](/study/algorithms/dynamic-programming/hirschberg/)에서 앞 절반의 배열을 `left`, 뒤 절반을 역방향으로 계산한 배열을 `right`라고 하면 `left[j] + right[n-j]`가 최대인 경계를 선택한다. 뒤집는 이유와 `n-j`의 의미는 해당 글의 정방향·역방향 DP 절에서 설명한다.

## 비트셋 DP 행 구현

아래 C++ 코드는 알파벳 대문자 A~Z를 입력으로 받는다. `Bitset`은 앞에서 본 워드별 연산을 묶은 자료형이고, `get_lcs`는 지정한 두 구간의 마지막 DP 행을 반환한다.

구간은 `[x1, x2)`, `[y1, y2)`다. `reversed = false`이면 앞에서부터, `true`이면 두 구간 모두 뒤에서부터 읽는다. 문자열을 복사하거나 실제로 뒤집지 않고 인덱스만 바꾼다. 두 번째 구간이 비어 있으면 빈 접두사의 길이인 `{0}`을 반환한다.

```cpp
#include <cstdint>
#include <string>
#include <vector>
using namespace std;

struct Bitset{
    vector<uint64_t> bits;

    Bitset(int bits = 0 ) : bits((bits + 63) / 64, 0) {}

    void set(int pos) {
        bits[pos / 64] |= (1ULL << (pos % 64));
    }

    Bitset operator-(const Bitset& other) const {
        Bitset res(bits.size() * 64);
        uint64_t borrow = 0;

        for(size_t i = 0; i < bits.size(); ++i) {
            uint64_t a = bits[i];
            uint64_t b = other.bits[i];
            uint64_t diff = a - b - borrow;

            borrow = (a < b) || (borrow && a == b);
            res.bits[i] = diff;
        }
        return res;
    }

    Bitset operator&(const Bitset& other) const {
        Bitset res(bits.size() * 64);
        for(size_t i = 0; i < bits.size(); ++i) {
            res.bits[i] = bits[i] & other.bits[i];
        }
        return res;
    }

    Bitset operator|(const Bitset& other) const {
        Bitset res(bits.size() * 64);
        for(size_t i = 0; i < bits.size(); ++i) {
            res.bits[i] = bits[i] | other.bits[i];
        }
        return res;
    }

    Bitset operator^(const Bitset& other) const {
        Bitset res(bits.size() * 64);
        for(size_t i = 0; i < bits.size(); ++i) {
            res.bits[i] = bits[i] ^ other.bits[i];
        }
        return res;
    }

    Bitset shl1_or1() const {
        Bitset res(bits.size() * 64);
        uint64_t carry = 1;

        for(size_t i = 0; i < bits.size(); ++i) {
            uint64_t new_carry = bits[i] >> 63;
            res.bits[i] = (bits[i] << 1) | carry;
            carry = new_carry;
        }
        return res;
    }
};

vector<int> get_lcs(string& s1, string& s2, int x1, int x2, int y1, int y2, bool reversed) {
    int lenS1 = x2 - x1;
    int lenS2 = y2 - y1;

    if (lenS2 == 0) {
        return {0};
    }

    Bitset match[26];

    for(int i = 0; i < 26; ++i) {
        match[i] = Bitset(lenS2);
    }

    for(int i = 0; i< lenS2; ++i){
        char c = reversed ? s2[y2 - 1 - i] : s2[y1 + i];
        match[c - 'A'].set(i);
    }

    Bitset S(lenS2);

    for(int i = 0; i < lenS1; ++i){
        char c = reversed ? s1[x2 - 1 - i] : s1[x1 + i];
        Bitset X = S | match[c - 'A'];
        Bitset Y = S.shl1_or1();
        S = X & (X ^ (X - Y));
    }

    vector<int> dp(lenS2 + 1, 0);
    for(int i = 0; i < lenS2; ++i){
        dp[i + 1] = dp[i] + ((S.bits[i / 64] >> (i % 64)) & 1);
    }
    return dp;
}
```

예제 전체를 정방향으로 비교하려면 다음처럼 호출한다.

```cpp
string a = "ACAYKP", b = "CAPCAK";
vector<int> row = get_lcs(a, b, 0, a.size(), 0, b.size(), false);
// row = {0, 1, 2, 3, 3, 3, 4}
// row.back() == 4
```

함수는 비트열에서 길이 배열까지 복원하므로 반환값에 `O(n)`개의 정수를 사용한다. 길이만 필요하다면 마지막 누적합 루프 대신 워드별 popcount의 합을 반환하도록 바꿀 수 있다. LCS 문자열을 복원하는 재귀와 출력 코드는 [18440. LCS 7 풀이](/study/algorithms/dynamic-programming/ruby/boj-18440/)에 있다.

## 시간·공간 복잡도

두 구간의 길이를 m, n이라고 하자. B를 저장하는 데 필요한 워드 수는 `W = ceil(n / 64)`다. A의 문자 하나를 추가할 때 W개의 워드를 순회하므로, DP 갱신의 시간은 `O(mW)`다.

대문자 26개의 마스크를 준비하는 데 `O(26W + n)`, 마지막 비트열에서 접두사 배열을 복원하는 데 `O(n)`이 든다. 따라서 위 함수의 전체 시간은 `O(m * ceil(n / 64) + n)`이다. 한 글자 이상인 두 번째 구간을 기준으로 하며, 빈 구간은 즉시 반환한다.

마스크와 비트 상태는 `O(26W)`개의 워드를 사용하고, 반환하는 DP 행은 `O(n)`개의 정수를 사용한다. 길이만 구해 popcount로 반환하면 정수 DP 행을 만들 필요가 없다. 길이 계산에서는 더 짧은 문자열을 B로 두어 비트 상태의 폭을 줄일 수 있다.

이 복잡도는 DP 행 한 번을 계산하는 비용이다. Hirschberg와 결합하면 부분 문제마다 마스크와 앞뒤 행을 다시 계산한다. 재귀를 포함한 비용과 부모 DP 배열의 수명은 [LCS 7 풀이](/study/algorithms/dynamic-programming/ruby/boj-18440/)에서 다룬다.

## 참고

- [Allison·Dix, A Bit-String Longest-Common-Subsequence Algorithm](https://allisons.org/ll/Publications/1986IPL/): DP 행의 차분을 비트열로 표현하고 시프트·뺄셈으로 갱신하는 알고리즘의 원문.
