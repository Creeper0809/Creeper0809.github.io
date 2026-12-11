---
title: "[DungeonStory 개발기] 듀얼 인코더를 통한 캐릭터의 후천적 특성 생성"
date: 2026-12-11 13:45:00 +0900
permalink: /gamedev/dungeon-story-distilled-trait-ai/
excerpt: "고정 조건표나 무거운 로컬 LLM 대신, 게임 규칙의 4단계 파워 예산 계산과 대형 모델의 판단을 증류한 90KB 듀얼 인코더를 결합해 캐릭터의 후천적 특성 SO를 조립하는 방법을 정리한다. 실제 Unity 코드 발췌와 25개 기본 의미 축, 오픈 WorldTagSO 공명 구조까지 함께 다룬다."
categories: ["게임 개발"]
tags: ["DungeonStory", "Unity", "개발일지", "AI", "지식 증류", "모드 지원"]
math: true
toc: true
toc_sticky: true
---

**DungeonStory**의 주민들은 던전 안에서 밥을 짓고, 변소 오물을 치우고, 겨울밤 빗속에서 침공을 막아내며 각자 다른 시간을 보낸다. 이런 경험이 쌓이면 주민에게 후천적 특성이 생기도록 만들고 싶었다. 소심한 신입이 겨울밤 습격을 버텨냈다면 야간 경계에 익숙해지거나 잠이 얕아질 수 있고, 화로 앞에서 오래 요리한 주민이라면 열기에 강해지면서 대식가 기질이 붙을 수도 있다.

처음 떠올린 방법은 흔한 조건표였다. 전투 횟수가 일정 기준을 넘으면 전투 특성을 주고, 요리를 많이 하면 요리 특성을 주는 식이다. 만들기는 쉽지만 복합 이력을 다루는 순간 금세 뻣뻣해진다. 부상 치료를 세 번이나 겪고 단짝의 간호를 받으며 버틴 요리사에게 어떤 조합을 줄지 `if` 분기로 다 적어 넣기 시작하면, 콘텐츠가 늘어날 때마다 규칙표가 먼저 무너진다.

반대로 로컬 LLM을 게임에 직접 넣는 방법도 생각해 보았다. 추론은 유연하지만 배포 용량이 수 기가바이트로 불어나고, 주민 여러 명이 동시에 각성할 때 CPU와 메모리 부담을 감당하기 어렵다. 게다가 추후 모드 지원을 염두에 두고 있어, 모더가 새 특성 부품 SO를 추가할 때마다 모델을 다시 학습시켜야 하는 구조도 피해야 했다.

그래서 역할을 둘로 나누어 정리했다. 밸런스 상한선은 게임 규칙이 숫자로 통제하고, 그 안에서 어떤 부품을 어떻게 조합할지는 대형 모델의 판단을 90KB 듀얼 인코더로 증류한 경량 모델에 맡긴다. 모드에서 새 SO나 새 태그가 추가돼도 모델을 다시 학습하지 않는 구조까지 함께 설계했다.

## 규칙과 AI의 경계

후천적 특성을 설계하면서 가장 먼저 정리한 부분은 게임 규칙과 AI가 각각 맡을 책임이다. 게임 규칙에 "요리 이력이 얼마 이상이면 요리 희귀 특성을 해금한다" 같은 분기를 넣으면, 결국 AI를 쓸 이유가 사라진다. 반대로 AI에게 모든 것을 열어 두면 평범하게 하루 일한 주민에게도 과도한 희귀 능력이 몰릴 수 있다.

그래서 게임 규칙은 파워 예산만 계산하고, AI는 그 예산 안에서 부품의 내용과 조합을 결정하도록 경계를 그었다. 이 계산은 아래 4단계로 이어진다.

### 1단계: 주민 경험 강도 계산

가장 먼저 주민이 얼마나 강렬한 경험을 쌓았는지 `0.0`에서 `1.0` 사이의 값인 `intensity`(경험 강도)로 계산한다. Unity의 `ResidentJournal`에는 주민이 직접 겪은 중요 사건 목록(`important`), 최근 활동 기록(`recent`), 그리고 소문 기억(`memories`)이 저장돼 있다. 별도의 저장 필드를 늘리지 않고 이 기록에서 경험 강도를 바로 유도한다.

각 사건 정의(`ResidentJournalEventSO`)에는 사건 자체의 강렬함 가중치인 `ExperienceIntensity`가 들어 있다. 침공 생존이나 중상 극복은 높고, 평범한 일상은 낮다. 본인이 직접 겪은 사건은 같은 일을 끝없이 반복해 점수를 부풀리지 못하도록 누적 횟수 `Count`에 로그 체감을 건다.

$$
\text{직접 기여} = \text{ExperienceIntensity} \times \left(1 + \log_2(\text{Count})\right)
$$

같은 사건을 1회 겪으면 1.0배, 2회는 2.0배, 4회는 3.0배, 8회는 4.0배, 16회는 5.0배로 증가 폭이 점점 줄어든다.

소문 기억(`memories`)에는 그 소문이 몇 단계를 거쳐 전해졌는지 나타내는 전달 횟수 `Hops`가 기록된다. `Hops == 0`이면 현장에서 직접 눈으로 목격한 사건이고, `Hops >= 1`이면 남에게 전해 들은 소문이다. 현장에서 직접 목격했고 아직 기억이 유효하며(`Alive(now)`), 본인의 직접 기록과 중복되지 않을 때만 소문 규칙의 목격 반영 배율(`WitnessIntensityScale`)을 곱해 더한다. 남에게 전해 들은 소문은 `0`으로 처리해 경험 강도를 부풀리지 않는다.

$$
\text{목격 기여} = \text{ExperienceIntensity} \times \text{WitnessIntensityScale}
$$

이렇게 모은 원점수 합계 `raw`를 마지막에 지수 포화 곡선으로 압축해 `0.0`에서 `1.0` 사이의 최종 경험 강도 `intensity`를 얻는다.

$$
\text{intensity} = 1 - e^{-\text{raw}}
$$

`raw`가 `0.0`이면 `0.00`, `0.3`이면 `0.26`, `0.8`이면 `0.55`, `1.5`면 `0.78`, `2.5`면 `0.92`가 된다. 실제 Unity C# 코드는 다음과 같다.

```csharp
// 저장된 저널과 직접 목격 기록에서 유도하므로 별도 저장 상태를 늘리지 않는다.
internal double ReadExperienceIntensity(double now)
{
    double raw = 0;
    for (int i = 0; i < important.Count; i++)
    {
        var record = important[i];
        double weight = record.Fact.Kind.ExperienceIntensity;
        if (weight > 0) raw += weight * (1.0 + Math.Log(Math.Max(1, record.Count), 2.0));
    }
    foreach (var record in recent)
    {
        double weight = record.Fact.Kind.ExperienceIntensity;
        if (weight > 0) raw += weight * (1.0 + Math.Log(Math.Max(1, record.Count), 2.0));
    }
    for (int i = 0; i < memories.Count; i++)
    {
        var memory = memories[i];
        // 직접 목격(Hops == 0)만 반영하고 전해 들은 소문(Hops >= 1)은 제외한다.
        if (memory.Hops != 0 || !memory.Alive(now)) continue;
        double scale = memory.Rule.WitnessIntensityScale;
        double weight = memory.Fact.Kind.ExperienceIntensity;
        if (scale <= 0 || weight <= 0 || HasDirectRecord(memory.Fact.Id)) continue;
        raw += weight * scale;
    }
    return raw <= 0 ? 0 : 1.0 - Math.Exp(-raw);
}
```

학습용 Colab 노트북에서는 실제 게임 저널 대신 45차원 주민 벡터의 생애 이력 중 가장 높은 3개 핵심 경험과 숙련 직업 최고치를 조합해 같은 `0.0 ~ 1.0` 범위의 `intensity`를 만든다.

### 2단계: 경험 강도를 허용 파워 예산으로 변환

구한 경험 강도 `intensity`를 바탕으로 그 주민이 감당할 수 있는 특성 파워의 하한선(`p_min`)과 상한선(`p_max`)을 계산한다.

$$
p_{\min} = 0.20 + 0.35 \times \text{intensity}, \qquad p_{\max} = 0.85 + 0.90 \times \text{intensity}
$$

경험 강도에 따라 허용 예산과 실제로 나올 수 있는 부품 조합의 폭이 자연스럽게 달라진다.

| 주민 상태 | `intensity` | 허용 예산 (`p_min` ~ `p_max`) | 나올 수 있는 조합 예 |
|---|---:|---|---|
| 갓 온 신입 | `0.00` | `+0.20 ~ +0.85` | 일반 장점 1개(`+0.65`), 또는 장점 1개와 개성 1개(`+0.35`) |
| 평범한 일상 | `0.30` | `+0.31 ~ +1.12` | 일반 장점 2개와 개성 1개(`+0.95`), 혹은 희귀 1개와 개성 1개(`+0.85`) |
| 숙련·중견 | `0.60` | `+0.41 ~ +1.39` | 희귀 모듈 1개(`+1.15~+1.25`) 단독, 또는 희귀 1개와 일반·개성 조합 |
| 격전 베테랑 | `0.90` | `+0.52 ~ +1.66` | 희귀(`+1.25`) + 일반(`+0.70`) + 개성(`-0.35`) = `+1.60` |

이 구간 덕분에 갓 온 신입에게는 과도한 희귀 능력이 붙지 않고, 격전이나 극한 환경을 버텨낸 베테랑은 별도의 분야 잠금 규칙 없이도 고파워 희귀 모듈을 자연스럽게 감당할 수 있다.

### 3단계: 특성 하나의 총 파워 점수 계산

Unity의 특성 자산(`ResidentTraitSO`)은 여러 개의 효과 부품(`ResidentTraitEffectSO`)과 발동 조건(`ResidentTraitConditionSO`)을 조립해 만든다.

효과 부품 하나하나에는 밸런스 가격을 뜻하는 `PowerValue`가 들어 있다. 일반 장점은 `+0.60 ~ +0.75`, 고파워 희귀 모듈은 `+1.05 ~ +1.25`, 낯가림이나 얕은 잠 같은 트레이드오프 부품은 `-0.25 ~ -0.35`다. 조건 SO에는 그 조건이 얼마나 까다로운지 나타내는 할인 배율 `PowerScale`이 들어 있다. 예를 들어 추운 환경 조건은 `0.55`, 야간(20~05시) 조건은 `0.60`, 실내 조건은 `0.70`으로 잡아 두었다. 조건이 붙은 효과는 상시 효과보다 발동 시간이 짧으므로 파워 가격을 자동으로 할인해 준다.

$$
\text{PowerValue} = \sum \text{상시 효과의 PowerValue} + \sum \Big(\text{조건의 PowerScale} \times \sum \text{조건부 효과의 PowerValue}\Big)
$$

실제로 계산해 보면 다음과 같다. 상시 효과로 `[희귀] 대장인 건설 ×1.35` (`+1.15`)와 `우울 -0.06` (`-0.30`)을 넣고, `[야간 20~05시 (PowerScale 0.60)]` 조건 아래에 `운반 ×1.20` (`+0.50`)을 붙이면 총 파워 점수는 `1.15 + (-0.30) + (0.60 × 0.50) = +1.15`가 된다.

Unity에서 특성을 컴파일할 때 이 총합 `totalPower`를 구하는 코드는 다음과 같다.

```csharp
internal ResidentTraitDefinition Compile(in ResidentTraitCompileContext context)
{
    string key = Id;
    double totalPower = 0;
    // 상시 효과는 할인 배율 1.0으로 합산한다.
    var compiled = new List<ResidentTraitEffect>(CompileEffects(effects, in context, key, 1d, ref totalPower));
    foreach (var group in conditionalEffects ?? Array.Empty<EffectGroup>())
    {
        group.condition.ValidatePower(key);
        // 조건부 효과는 해당 조건의 PowerScale을 곱해 할인된 파워를 합산한다.
        var groupEffects = CompileEffects(group.effects, in context, key, group.condition.PowerScale, ref totalPower);
        compiled.Add(group.condition.IsLive
            ? new LiveConditionalEffects(group.condition.CompileLive(in context), groupEffects)
            : new StaticConditionalEffects(group.condition.Compile(in context), groupEffects));
    }
    return new ResidentTraitDefinition(key, label, string.Join("\n", lines), compiled.ToArray(), totalPower);
}

private static ResidentTraitEffect[] CompileEffects(
    ResidentTraitEffectSO[] effects, in ResidentTraitCompileContext context, string key,
    double powerScale, ref double totalPower)
{
    var compiled = new ResidentTraitEffect[effects.Length];
    for (int i = 0; i < effects.Length; i++)
    {
        effects[i].ValidatePower(key);
        totalPower += effects[i].PowerValue * powerScale;
        compiled[i] = effects[i].Compile(in context);
    }
    return compiled;
}
```

### 4단계: AI가 예산 안에서 부품을 고르고 맞추는 절차

경량 AI 모델이 후보 SO 부품 각각에 대해 보정된 확신도 `e_prob`(`0~100%`)를 출력하면, 조합기(`select_parts_within_budget`)가 허용 예산 `[p_min, p_max]` 안에서 최적의 부품 조합을 고른다.

단순히 확신도 순서대로 먼저 뽑아 두고 예산 초과 시 확신도가 낮은 부품부터 빼는 탐욕(greedy) 방식에는 함정이 있다. 예를 들어 예산 상한 `p_max`가 `+0.85`인 신입에게 확신도 80%짜리 `+1.15` 부품과 확신도 60%짜리 `+0.65` 부품이 함께 올라오고 마땅한 단점 부품이 없다면, 탐욕 방식은 확신도가 더 낮은 `+0.65`를 먼저 버린 뒤 혼자서도 예산을 넘는 `+1.15`만 남긴 채 멈춰 버린다.

이 문제를 피하기 위해 확신도 상위 후보(장점 상위 `top_pos = 10`개와 개성·트레이드오프 상위 `top_neg = 6`개, 최대 16개)를 추린 뒤, 제한 배낭 탐색으로 유효한 조합 전체를 직접 비교한다. 각 부품의 선택 이득(`gains`)은 채택 기준 확률 `prob_threshold`(v4 기준 `0.30`)을 중심으로 한 로그 오즈 차이로 계산한다.

$$
\text{gain}(i) = \log\frac{p_i}{1 - p_i} - \log\frac{\tau}{1 - \tau}
$$

여기서 `p_i`는 부품의 보정 확신도, `tau`는 기준 확률(`0.30`)이다. 확신도가 기준보다 높으면 양수 이득을 얻고, 기준보다 낮으면 음수 비용이 된다. 탐색 중에는 같은 기능끼리 충돌하지 않도록 상충 그룹 이름(`group`, 예: `강철 멘탈`과 `예민한 신경`은 모두 `stress`)의 중복을 막고, 부품 개수는 `1`개에서 `max_parts`(5개) 사이, 파워 합계는 `[p_min, p_max]` 안에 들어오는 조합만 후보(`valid_combos`)로 모은다. 남은 단점을 전부 붙여도 상한을 넘기는 가지는 `rem_min_neg`로 미리 잘라낸다.

```python
def select_parts_within_budget(candidate_parts, e_prob, min_budget, max_budget,
                               max_parts=5, prob_threshold=0.30, stochastic=False):
    pos_idx = sorted([i for i, p in enumerate(candidate_parts) if p["power"] > 0], key=lambda i: -e_prob[i])[:10]
    neg_idx = sorted([i for i, p in enumerate(candidate_parts) if p["power"] < 0], key=lambda i: -e_prob[i])[:6]
    pool = pos_idx + neg_idx
    tau_logit = math.log(prob_threshold / (1.0 - prob_threshold))
    gains = [math.log(np.clip(e_prob[i], 1e-4, 1 - 1e-4) / (1 - np.clip(e_prob[i], 1e-4, 1 - 1e-4))) - tau_logit for i in pool]
    powers = [float(candidate_parts[i]["power"]) for i in pool]
    groups = [candidate_parts[i]["group"] for i in pool]

    # 남은 후보의 음수 파워 합계로 가지치기 하한선을 미리 계산한다.
    rem_min_neg = [0.0] * (len(pool) + 1)
    for k in range(len(pool) - 1, -1, -1):
        rem_min_neg[k] = rem_min_neg[k + 1] + (powers[k] if powers[k] < 0 else 0.0)

    valid_combos, cur_idx, used_groups = [], [], set()

    def dfs(start, cur_power, cur_score):
        if cur_idx and (min_budget - 1e-6 <= cur_power <= max_budget + 1e-6):
            valid_combos.append((cur_score, tuple(cur_idx)))
        if len(cur_idx) >= max_parts or start >= len(pool):
            return
        if cur_power + rem_min_neg[start] > max_budget + 1e-6:
            return
        for k in range(start, len(pool)):
            if groups[k] in used_groups:
                continue
            used_groups.add(groups[k])
            cur_idx.append(pool[k])
            dfs(k + 1, cur_power + powers[k], cur_score + gains[k])
            cur_idx.pop()
            used_groups.remove(groups[k])

    dfs(0, 0.0, 0.0)
    valid_combos.sort(key=lambda item: -item[0])
    pick = valid_combos[0][1]
    return [(candidate_parts[i], float(e_prob[i])) for i in pick]
```

이 방식으로 아까의 `p_max = +0.85` 사례를 돌리면 결과가 깔끔하게 갈린다. 어울리는 단점이 없다면 `+1.15` 단독은 예산 초과로 아예 후보에서 탈락하고 예산에 맞는 `+0.65`가 정확히 선택된다. 반대로 어울리는 `-0.30` 개성 부품이 함께 올라왔다면 `+1.15 + (-0.30) = +0.85` 조합이 유효 후보로 남아 더 높은 총점을 얻어 채택된다. 확률 추첨 모드(`stochastic = True`)에서는 유효 조합 상위 6개 사이에서 소프트맥스 확률로 뽑기 때문에, 어떤 결과를 뽑아도 예산과 상충 규칙을 어기지 않는다.

이 4단계에서 쓰이는 예산 계수(`0.20`, `0.35`, `0.85`, `0.90`)나 채택 기준 확률 `prob_threshold`는 추후 Unity의 `ResidentRoutineSO` 같은 불변 설정 SO로 옮겨 두면 코드 수정 없이 밸런스를 바로 조정할 수 있다.

## 지식 증류와 90KB 듀얼 인코더

### 큰 모델의 판단을 90KB 학생 모델로 증류하기

4단계 조합기가 쓰게 될 각 부품의 확신도(`e_prob`), 칭호, 성격 변화, 각성 일지를 만들어 내는 쪽이 경량 학생 모델이다. 복합 생애 이력을 읽고 맥락에 맞는 조합을 고르는 일은 오프라인 GPU 환경에서 대형 언어 모델(교사)에게 맡기고, 그 판단 결과만 작은 신경망(학생)에 옮겨 담는 지식 증류(Knowledge Distillation) 방식을 택했다.

학생 모델의 입력 벡터 `x`는 총 45차원이다. 현재 상태 24차원(성격 5축, 기분, 집착, 허기·갈증·수면·재미·위생, 부상·질병·젖음, 친밀도·연애·결혼·동거·단골, 추위·더위·밤·비)과 누적 생애 이력 21차원(근접 침공 생존, 원거리 사냥, 마법 의식, 경비·포로·동물 관리, 원정, 약탈 목격, 건설·운반, 정밀 제작·수선, 연구·배관, 조리, 농사·채집, 타인 치료, 부상 극복, 청소·위생, 오물·퇴비·악취 노출, 한파, 열기, 붕괴 인내, 야간 근무, 상점 거래, 유대·공연)을 이어 붙였다.

Colab 학습 파이프라인에서는 GPU VRAM에 맞춰 교사 모델을 자동 선택한다(A100은 `EXAONE-4.0-32B`, L4는 `Qwen3-14B`, T4는 `Qwen3-8B`). 가상 주민 1,000명의 45차원 벡터를 한국어 생애 요약문으로 바꾼 뒤, 2단계에서 계산한 허용 파워 예산과 52개 바닐라 SO 목록을 함께 넘겨 JSON으로 특성을 조립하게 한다. 교사가 만든 결과는 예산 준수, `group` 중복 없음, 칭호와 성격 변화 범위, 각성 일지 문장 금칙어 검사를 통과한 것만 학습 데이터로 채택한다.

초기 프로토타입에서는 단순 이진 교차 엔트로피로 학습했더니 상위 부품의 확신도가 `99~100%`로 포화되는 문제가 생겼다. 확률이 100%에 붙어 버리면 비슷한 인생을 산 두 주민이 매번 똑같은 조합만 뽑게 된다. 이를 잡기 위해 정답 타깃을 `0.03`과 `0.88`로 완화하는 Label Smoothing을 적용하고, 학습 시 Dropout과 약한 가우시안 입력 노이즈를 섞어 과적합을 줄였다. 학습이 끝난 뒤에는 검증셋의 Brier Score를 최소화하는 보정 온도 `best_T`를 찾아 로짓을 나누어 주고, 런타임 추첨 시 보정된 확률로 샘플링해 비슷한 이력의 두 주민도 예산 안에서 조금씩 다른 개성 조합을 얻게 했다.

신경망 내부 활성화 함수는 전부 `ReLU`만 사용한다. Unity에 얹을 때 ONNX 런타임이나 외부 ML 패키지 없이 순수 C# 행렬 곱과 `Mathf.Max(0f, x)`만으로 추론을 끝낼 수 있고, 순수 신경망 가중치 크기도 float32 기준 93.2KB에 그친다.

### 모드 SO를 재학습 없이 받아들이는 듀얼 인코더

학생 모델을 처음 구성할 때 부품 출력층은 `Linear(64, 30)`처럼 바닐라 SO 개수에 고정된 분류 헤드였다. 이 방식은 개발 도중 바닐라 SO를 하나 추가하거나 모더가 새로운 특성 부품 SO를 만들어 넣는 순간 출력 차원이 어긋나 모델 전체를 다시 학습해야 한다.

이 문제를 풀기 위해 고정 분류 헤드를 **듀얼 인코더(Dual-Encoder)**로 교체했다. 핵심은 주민과 SO 부품을 각각 같은 32차원 의미 공간의 단위 벡터로 바꾼 뒤 코사인 내적으로 적합도를 재는 것이다.

```python
class DistilledLifeAI(nn.Module):
    def encode_parts(self, part_sem: torch.Tensor) -> torch.Tensor:
        # 각 SO 부품의 27차원 의미 벡터(part_sem)를 64차원 은닉층(part_fc1)과
        # 32차원 출력층(part_fc2)에 통과시켜 정규화된 부품 임베딩으로 변환한다.
        ph = self.part_drop(F.relu(self.part_fc1(part_sem)))
        return F.normalize(self.part_fc2(ph), dim=-1)

    def forward_all(self, x: torch.Tensor, part_sem: torch.Tensor):
        h = self.encode_shared(x)                              # 주민 45D -> 64D 공유 특징
        nar_q = F.normalize(self.nar_proj(h), dim=-1)          # 각성 일지 검색용 32D 쿼리
        res_part_q = F.normalize(self.res_part_proj(h), dim=-1)# SO 부품 매칭용 32D 주민 쿼리
        part_emb = self.encode_parts(part_sem)                 # 후보 SO M개 -> (M, 32) 임베딩
        p_scale = self.part_logit_scale.exp().clamp(max=16.0)  # 코사인 유사도 증폭 스케일
        e_log = (res_part_q @ part_emb.T) * p_scale + self.part_bias
        return nar_q, e_log, self.prefix_head(h), self.suffix_head(h), torch.tanh(self.delta_head(h)) * 0.6
```

코드의 각 변수가 맡는 역할은 단순하다. `h`는 주민의 45차원 상태와 이력을 압축한 64차원 공유 표현이다. 여기서 갈라져 나오는 `res_part_q`는 "이 주민에게 어떤 결의 능력이 어울리는가"를 담은 32차원 쿼리 벡터이고, `part_emb`는 후보로 들어온 SO 부품 `M`개를 각각 32차원 공간에 배치한 벡터다. 두 벡터의 행렬 곱 `res_part_q @ part_emb.T`가 주민과 각 부품 사이의 코사인 유사도가 된다. 코사인 값은 `-1`에서 `+1` 사이로 폭이 좁기 때문에 학습 가능한 증폭 계수 `p_scale`을 곱하고 기준선 오프셋 `part_bias`를 더해 최종 로짓 `e_log`를 만든다.

이 구조에서는 후보 SO가 52개든 모드가 200개를 더 얹어 252개가 되든 모델 가중치를 바꿀 필요가 없다. 새로 들어온 SO의 의미 벡터(`part_sem`)만 `encode_parts`에 통과시키면 즉시 `e_log`와 보정 확률이 나온다. 학습 중에는 52개 바닐라 SO의 의미 벡터에도 미세한 노이즈(`±0.04`)를 섞어 52개의 고립된 점만 암기하지 않고 연속적인 의미 공간으로 일반화되도록 유도했다.

## 25개 기본 의미 축과 오픈 WorldTagSO 공명

### 실제 스탯 기반 25개 기본 의미 축

듀얼 인코더를 만들고 나면 바로 다음 질문이 따라온다. 새 SO가 늘어나도 재학습은 필요 없지만, **부품 의미 벡터(`part_sem`)의 입력 차원 자체에 없는 새 태그가 필요하면 어떻게 되는가**다.

부품 인코더의 첫 번째 층 `part_fc1`은 고정된 차원을 받는다. 그래서 기본 의미 축은 처음부터 게임 전체 시스템을 덮는 기저로 넓게 잡아 두어야 한다. 실제 프로젝트의 `Assets/Settings/World`에 등록된 `PerformanceFormulaSO` 스탯과 최근 구현한 위생·배관·퇴비 시스템을 전수 확인해 25개 기본 의미 축을 확정했다. 여기에 SO의 `powerValue`에서 자동으로 채워지는 `is_positive`(장점이면 `+1`, 개성·트레이드오프면 `-1`)와 `power_norm`(파워를 `1.5`로 나눈 정규화 크기) 2축을 더해 총 27차원이 된다.

특히 위생 쪽은 청소와 결벽을 다루는 `hygiene_clean`과 재래식 변소 수거·퇴비·악취 가스·오염 내성을 다루는 `filth_hardy`로 갈랐다. 추위(`cold_hardy`)와 열기(`heat_hardy`), 친화(`social_bond`)와 고독(`solitude`)을 따로 둔 것과 같다.

| 분류 | 기본 의미 축 (25개) | 연결되는 게임 스탯과 시스템 |
|---|---|---|
| 전투·보안 (6) | `combat_melee`, `combat_ranged`, `arcane_magic`, `vigilance`, `warden_tame`, `mobility` | 근접·원거리·마법, 경비·함정·위험감지, 포로·동물 관리, 이동·원정 |
| 생산·공학 (6) | `construct_build`, `craft_precision`, `engineering`, `haul_labor`, `cooking_food`, `nature_farm` | 건설·철거, 제작·수선 품질, 연구·배관·기계, 운반·채석·벌목, 조리·도축, 농사·채집 |
| 의료·생존 (7) | `medical_care`, `resilience`, `hygiene_clean`, `filth_hardy`, `cold_hardy`, `heat_hardy`, `vitality_need` | 타인 치료·수술·구조, 자기 면역·질병·식중독 저항, 청소·결벽, 오물·악취 내성, 한파·열기, 식욕·수면·피로 |
| 사회·정신 (6) | `mental_grit`, `hospitality_trade`, `perform_art`, `social_bond`, `solitude`, `nocturnal` | 멘탈·붕괴 내성, 접대·상점·협상, 공연·여가, 친화·연애·가족, 군중 민감·고독, 야간 리듬 |

신경망 학습에서 주의할 점이 하나 있다. 25개 축을 만들어 두고도 학습용 SO 풀에 한 번도 쓰이지 않는 축이 남으면, 그 축의 가중치는 경사 하강을 받지 못해 랜덤값으로 남는다. 그래서 바닐라 학습 SO 풀을 52종(일반 29, 희귀 10, 트레이드오프 13)으로 넓혀 25개 축 모두가 최소 2개 이상의 SO에 연결되도록 맞췄다.

### 25축 바깥의 모드 태그를 처리하는 오픈 공명 채널

그럼에도 모더가 이 25개 축에 없는 새 메커닉을 만들 수 있다. 예를 들어 낚시 모드를 추가하면서 `#mod:fishing`이라는 새 `WorldTagSO`를 만드는 경우다. 기본 25축 조합(`nature_farm + solitude + cold_hardy`)만으로는 겨울밤에 혼자 낚시만 80번 한 주민과 겨울밤에 혼자 요리만 80번 한 주민을 정밀하게 가르기 어렵다.

이를 보완하기 위해 최종 적합도를 두 채널의 합으로 설계했다.

$$
\text{Score}(R, P) = \text{DualEncoder}(R_{\text{45D}}, P_{\text{27D}}) + \alpha \cdot \text{OpenTagResonance}(R_{\text{일지 태그}}, P_{\text{SO 태그}})
$$

첫 번째 채널은 90KB 듀얼 인코더로, 25개 기본 축에서 성격과 환경, 트레이드오프, 바닐라 특성과의 조합을 추론한다. 두 번째 채널인 **오픈 `WorldTagSO` 공명**은 고정 차원이 없는 사전 기반 대조다. 모더가 새 `WorldTagSO`(`#mod:fishing`)를 만들어 일지 이벤트 SO(물고기 낚음)와 특성 부품 SO(강태공) 양쪽에 달아 두면, 런타임에 주민 일지에 쌓인 태그 빈도(`resident_open_tags`)와 부품 SO에 붙은 태그(`open_tags`)가 겹치는 비율만큼 공명 보너스(`OPEN_TAG_RESONANCE_ALPHA`)를 로짓에 직접 더한다.

```python
OPEN_TAG_RESONANCE_ALPHA = 3.4  # 미학습 모드 WorldTagSO가 일치할 때 더하는 최대 로짓 보너스

def open_tag_resonance_logit(resident_open_tags: dict[str, float] | None, part: dict) -> float:
    if not resident_open_tags or not part.get("open_tags"):
        return 0.0
    p_map = {str(t): 1.0 for t in part["open_tags"]} if isinstance(part["open_tags"], (list, tuple, set)) else part["open_tags"]
    # 주민 일지에 쌓인 해당 태그 강도(0~1)와 SO 태그 가중치를 대조해 0~1 일치율을 구한다.
    num = sum(float(resident_open_tags.get(t, 0.0)) * float(w) for t, w in p_map.items())
    denom = max(1e-6, sum(abs(float(w)) for w in p_map.values()))
    return OPEN_TAG_RESONANCE_ALPHA * float(np.clip(num / denom, 0.0, 1.0))
```

똑같이 겨울밤에 소심한 두 주민이 각성할 때, 일지에 `#mod:fishing`이 쌓인 주민은 2번 채널의 공명 보너스 덕분에 `강태공` 부품이 상위로 올라오고, 나머지 슬롯에는 1번 듀얼 인코더가 겨울밤과 소심한 성격에 맞는 `추위 내성`이나 `낯가림`을 자연스럽게 붙여 준다. `#mod:fishing` 기록이 없는 주민은 공명 보너스가 `0`이라 `강태공`이 탈락하고 자신의 실제 이력에 맞는 특성을 받는다. 새 태그가 100개 늘어나도 모델 재학습이나 하드코딩 분기가 필요 없다.

## Colab L4 1,000명 증류 실측 결과

### 교사 데이터 편향 수정과 최종 분포

실제 Colab L4(22GB VRAM) 환경에서 사전 4-bit 양자화 교사 모델(`unsloth/Qwen3-14B-bnb-4bit`)로 1,000명 라벨링을 돌리면서 프롬프트와 검증 단계의 허점 네 가지를 발견해 고쳤다.

처음에는 교사 모델이 52개 부품의 소수점 파워를 암산하다 0.05만 어긋나도 응답 전체를 버리는 바람에 유효율이 2%까지 떨어졌다. 이를 고치기 위해 교사가 고른 부품 목록 자체에서 벗어나는 새 부품을 추가하지 않되, 교사가 직접 선택한 부품들 안에서 `[p_min, p_max]`에 들어오는 최우선 부분집합을 파이썬이 맞추도록 바꿨더니 유효율이 95~96%로 올라갔다.

1차 1,000명 수집에서는 세 가지 데이터 편향도 드러났다. 프롬프트 JSON 예시에 구체적인 숫자를 적어 두었더니 교사가 모든 주민의 성격 변화(`delta`)를 예시값 그대로 복사했고, 바이오그래피 마지막 줄에 매번 청결도 수치를 붙였더니 최근성 편향으로 위생 부품이 46%나 몰렸다. 개성(음수 부품) 목록도 순서가 고정돼 있어 첫 줄 항목에만 쏠렸다. 예시 숫자를 자리표시자로 바꾸고, 실제 오물 이력이 높을 때만 오염 배경을 언급하며, 매 프롬프트마다 부품과 칭호 메뉴 순서를 섞는 셔플을 적용한 뒤 1,000명을 다시 수집했다.

수정된 최종 1,000명 교사 데이터에서는 고유 SO 부품 조합이 207가지에서 508가지로, 고유 칭호가 106가지에서 184가지로 늘었다. 부품 개수 분포는 1개 124건, 2개 436건, 3개 396건, 4개 44건으로 3~4부품 입체 조합이 44%를 차지했고, 개성 부품도 예민한 신경(244), 얕은 잠(75), 대식가(56), 늘 경계(33), 우울(25) 등 여러 종류가 고르게 나왔다.

### 학생 모델 학습 지표와 모드 Zero-Shot 검증

1,000명 교사 데이터로 25축 듀얼 인코더 학생 모델을 100에폭 학습하는 데 L4 기준 9.46초가 걸렸다. 검증셋 기준 52종 SO 중 Top-3 일치율은 53.1%, 성격 5축 변화 MAE는 0.125였고, Temperature Scaling(최적 온도 0.80, Brier Score 0.0311) 보정 뒤 1위 확신도는 최소 13.8%, 중앙값 51.8%, 최대 93.7%로 분포해 100% 과신 포화가 해소됐다. 순수 신경망 가중치는 93.2KB이며, 각성 일지 1,000문장 임베딩까지 포함한 압축 번들 크기는 252.0KB다.

학습이 끝난 모델의 가중치를 전혀 바꾸지 않고, 학습 때 한 번도 등장하지 않은 가상 모드 SO 3종을 후보에 추가해 Zero-Shot 적합도를 측정했다.

| 테스트 주민 | 야간 불침번 (모드) | 지하 하수·퇴비 (모드) | 연금술·약탕 (모드) | 판정 |
|---|---:|---:|---:|---|
| 겨울밤 빗속 침공·약탈 생존 신입 | **15.8%** | 3.0% | 0.5% | 해당 모드 1위 |
| 변소 오물·퇴비·배관 과묵 일꾼 | 2.2% | **38.3%** | 0.6% | 해당 모드 1위 (최종 조합 편입) |
| 화로 요리·동료 치료 주방장 | 0.8% | 1.6% | **23.5%** | 해당 모드 1위 |

세 주민 모두 자신의 이력에 해당하는 미학습 모드 SO에 가장 높은 적합도를 부여했고, 변소·퇴비·배관 일꾼은 재학습 없이 `오물·악취 둔감(64%) + [모드] 지하 하수·퇴비 관리(38%)` 조합으로 즉시 편입됐다.

2단계 오픈 `WorldTagSO` 공명 대조 실험에서는 똑같은 겨울밤 소심 스탯을 가진 두 주민에게 25축 바깥의 신규 태그 `#mod:fishing`을 달아 둔 `[모드] 강태공 낚시 ×1.25`를 적용했다. 일지에 `#mod:fishing` 이력이 95% 쌓인 주민 A는 강태공 확률이 71.0%로 올라가 `[모드] 강태공 낚시(71%) + 재배·수확·채집(61%) + 예민한 신경(17%)` 3부품 조합을 받았고, `#mod:fishing` 이력이 0%인 주민 B는 4.1%로 탈락해 바닐라 `재배·수확·채집(61%)`만 선택됐다.

다만 테스트 1의 침공 생존 신입에게 채택 기준(30%)보다 낮은 `청소·위생 관리(25.6%)`가 음수 개성과 함께 1개 끼어든 사례가 관찰됐다. 제한 배낭 탐색에서 `prob_threshold`와 음수 이득 페널티를 약간 높여 잡으면 정리되는 범위이며, 교사 데이터 1,000명 자체를 다시 수집할 필요는 없다.

## 현재 구현 상태와 다음 단계

Unity 프로젝트 안에서는 1단계와 3단계의 토대가 되는 모듈형 특성 부품과 경험 강도 계산을 구현해 검증을 마쳤다. 8종의 특성 효과·조건 SO(`ResidentPerformanceScaleSO`, `ResidentMoodScaleSO`, `ResidentPersonalityBiasTraitSO`, 시간·환경·실내외 조건 SO)와 `PowerValue`·`PowerScale` 계산, 그리고 일지 이벤트와 직접 목격 소문(`Hops == 0`)에서 파생되는 `ReadExperienceIntensity` 계산이 동작하며, 관련 계약 테스트 12건을 통과했다.

Colab L4 환경에서는 45차원 주민 스키마와 25축(27차원) 듀얼 인코더, 52종 바닐라 SO 풀, 4단계 제한 배낭 조합기, 오픈 `WorldTagSO` 공명 채널까지 1,000명 본 학습을 마치고 252.0KB 압축 번들을 생성했다.

다음 단계에서는 생성된 번들을 Unity 프로젝트로 가져와 외부 라이브러리 없는 순수 C# 추론 로더를 작성하고, 실제 플레이 중 주민 일지에서 후천적 특성이 각성되고 저장·복원되는 경로까지 연결할 계획이다.
