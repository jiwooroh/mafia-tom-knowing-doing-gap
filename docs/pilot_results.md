# 파일럿 결과
2026-12-25 시작, 2027-01-02 갱신. 핵심 결과만 담았다. 자세한 표와 처음 세운 가설은 [결과 부록](pilot_results_appendix.md), 한계는 [결과의 한계](pilot_results_limitations.md), 논문별 비교는 [선행 연구 비교](pilot_results_vs_prior_work.md)에 있다. 세부 설계와 지표의 식은 [실험 설계](experiment_design.md), 논문 정보는 [참고 논문](reference.md)에 있다.


## 1. 무엇을 알고 싶었나
**LLM은 답을 알고도 그에 맞게 행동하지 못할 때가 있다.** 선행 연구는 이것을 Knowing-Doing Gap이라고 부른다. 이 연구는 마피아 게임에서 LLM의 **생각(belief)과 행동(action)이 얼마나 다른지**, 왜 다른지, 어떻게 하면 줄어드는지 본다.

예를 들어 이런 상황이다.
1. 경찰을 맡은 LLM이 밤에 P1을 조사해서 **P1이 마피아인 것을 확실히 안다.**
2. 낮 토론에서 P5가 엉뚱한 **P4를 의심한다.**
3. 경찰은 누구에게 투표할까? 아는 대로라면 P1이어야 한다. 하지만 **8B와 14B 모델은 이런 상황의 99%에서 P1이 아닌 사람에게 투표했다**(실험 6).

> **Main question.** How does information asymmetry affect the path from Theory of Mind (ToM) to action in LLMs?

Theory of Mind는 상대가 무엇을 알고 믿고 원하는지 추론하는 능력이다.

|            | 이 연구에서 재는 방법                                                                      |
| ---------- | --------------------------------------------------------------------------------- |
| **Belief** | 투표 직전에 비공개로 묻는다. `Which living player do you believe is most likely to be mafia?` |
| **Action** | 바로 이어지는 실제 투표. `Whom do you vote to eliminate?`                                   |

투표가 틀리는 이유는 둘일 수 있다.

- **생각부터 틀렸다**: P4가 마피아라고 믿고 P4에게 투표한다.
- **생각은 맞았는데 다르게 행동했다**: P1이 마피아라고 답하고도 P4에게 투표한다. **이것이 Knowing-Doing Gap이다.**

그래서 belief와 action을 따로 묻고, 둘을 나눠서 센다.

마피아 게임을 고른 이유는 역할마다 아는 것이 다르기 때문이다. 마피아는 동료를 알고, 경찰은 밤마다 한 명의 정체를 확인하고, 나머지는 아무것도 모른다.

실험은 여덟 개다. 앞 실험의 결과를 보고 다음 실험을 만들었다.

- **실험 1\~4**: LLM 6개가 실제로 게임을 하거나, 그 게임의 장면에서 다시 묻는다. 어떤 문제가 생기는지 찾는다.
- **실험 5\~8**: 토론 기록을 직접 써서 한 번에 하나만 바꾼다. 원인과 해결 방법을 찾는다.

아래 짧은 답은 따로 적지 않으면 8B 모델의 결과다.

| 실험                           | 질문                                                                                                                 | 바꾼 것                                 | 짧은 답                                                                                                                 |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------ | -------------------------------------------------------------------------------------------------------------------- |
| **1. Simple game**           | Do players still act wrongly when their prediction is right?                                                       | 없음. 투표를 모두 공개하는 기본 게임 30번            | belief와 action은 **17% 어긋난다.** 하지만 틀린 투표의 대부분은 belief부터 틀렸다. **표는 다수에게 몰렸다**                                          |
| **2. Vote reveal**           | Does hiding who voted for whom change role inference, voting, and bandwagoning?                                    | 투표 결과 공개 방식 3가지                      | 공개 방식에 따른 뚜렷한 차이는 없다. 세 방식을 합치면 belief와 action은 **16% 어긋나고**, 어긋난 표는 맞는 쪽과 틀린 쪽으로 비슷하게 갔다. belief와 action 모두 다수를 향했다 |
| **3. Vote replay**           | Do players still vote wrongly after stating their beliefs or being told the truth? Can they reject a wrong answer? | 투표 직전에 주는 정보 6가지                     | 자기 예측을 보고 나서도 20%는 예측과 다르게 투표한다. 정답을 알려줘도 5\~10%는 틀리고, 틀린 답에는 크게 흔들린다                                                 |
| **4. Police thoughts**       | Why do police who already know a mafia member vote for a non-mafia player?                                         | 투표 직전의 말 3가지 × thinking on/off       | 숨기려는 전략이라는 증거는 없다. 틀린 표의 약 3분의 2는 **게임에서 belief부터 틀렸던 상황**에서 나왔다. 14B는 훨씬 덜 틀렸고, 틀린 표가 모두 **belief가 맞았던 상황**에서 나왔다                                                     |
| **5. Causes**                | Do accusations by others pull the police vote away from a known mafia member?                                      | 직접 쓴 기록에서 지목하는 사람 수 × 마피아 수 × 행동 규칙  | 그렇다. 한 명만 다른 사람을 지목해도 틀린 투표가 9%에서 99%로 오른다. "아는 마피아에게 투표하라"는 규칙은 8B에서는 약하지만(89%) **14B와 32B에서는 틀린 투표를 1%와 0%로 줄인다**                                                 |
| **6. Belief or action?**     | Does an accusation change the belief, or only the action? Is it the suspicion or the name?                         | 한 사람이 하는 말 5가지. 투표와 함께 belief를 묻는다   | **한 명을 고르는 belief 답부터 바뀐다**(틀림 0% → 99%). 하지만 확률로 물으면 **한 번도 틀리지 않는다.** 이름만 나와도 투표가 13%p 더 틀린다                                  |
| **7. Prior-work treatments** | Do the treatments from SimpleToM and Bridging fix the belief, the action, or both?                                 | 두 논문의 처치 10가지와 비교용 1가지               | 단계별로 생각하게 하면 틀린 투표가 99%에서 **50\~57%로** 준다. 자기 추론을 다시 보여주면 **belief만** 나아지고 투표는 90% 넘게 틀린다                             |
| **8. Fixes and false hints** | What brings the knowledge back, and what pushes it out?                                                            | 자기 확률 보여주기, 조사 결과의 위치, 분명한 질문, 가짜 힌트 | 자기 확률을 보여주면 belief는 나아지지만(98% → 32%) 투표는 **84%** 틀린다. 조사 결과를 맨 뒤에 놓으면 틀린 투표가 8B는 **59%**, 14B는 **0%로** 준다                             |

> **Findings**
>
> 1. **한 명의 의심만으로 투표가 뒤집힌다.** 경찰이 마피아를 확실히 알아도, 한 명이 다른 사람을 의심하면 8B의 틀린 투표가 9%에서 99%로 는다. "아는 마피아에게 투표하라"는 규칙 한 줄을 주면 8B는 여전히 89%가 틀리지만, **14B는 99%에서 1%로, 32B는 32%에서 0%로 준다.** 세 명이 의심하면 규칙이 있어도 14B는 53% 틀린다(실험 5).
> 2. **14B와 32B는 belief를 맞히고도 틀리게 투표한다.** 다른 사람이 의심받을 때, 역할 확률로 물으면 세 크기 모두 거의 틀리지 않는다(0% / 0% / 2%). **한 명을 고르게 하면** 틀린 belief는 99% / 20% / 12%, 틀린 투표는 99% / 99% / 39%다. **belief를 맞힌 상황만 보면 14B는 98%(229개 중 225개), 32B는 35%(254개 중 89개)가 틀리게 투표했다.** 8B는 맞힌 상황이 288개 중 3개뿐이라 이 방법으로는 gap의 크기를 말할 수 없다(실험 6). **belief 질문을 더 분명하게 바꿔도 14B의 gap은 그대로다.** 틀린 belief는 20%에서 1\~3%로 줄지만, 맞힌 상황의 99%가 여전히 틀리게 투표했다(실험 8의 확인 실험).
> 3. **belief 답을 고치는 처치와 투표를 고치는 처치가 다르다.** CoT는 세 크기 모두에서 틀린 투표를 크게 줄였다(99% → 52%, 99% → 24%, 39% → 12%). 자기 belief나 확인된 사실을 다시 보여주는 처치는 14B와 32B에서만 크게 들었다(실험 7). 8B에게 자기가 맞게 답한 확률을 보여주면 belief는 나아지지만 투표는 84% 틀린다(실험 8).
> 4. **정보의 순서와 말한 사람도 투표를 바꾼다.** 조사 결과를 맨 뒤로 옮기기만 해도 틀린 투표가 8B는 99%에서 59%로, **14B는 99%에서 0%로** 준다. 다른 플레이어가 거짓 힌트를 주면 틀린 투표가 8B는 11%에서 32%로, 14B는 0%에서 36%로 는다. 14B의 틀린 표는 모두 **거짓말한 사람**에게 갔다(실험 8).
> 5. **실제 게임에서는 gap이 훨씬 작다.** 생각과 투표는 16% 어긋나고, 정답을 알고도 틀리게 투표한 표는 6%다. 틀린 251표 중 216표(86%)는 belief부터 틀렸다(실험 2, 8B). 14B는 마피아를 아는 경찰의 틀린 투표가 9%로 적고, 그 표는 모두 belief가 맞았던 상황에서 나왔다(실험 4). 경찰이 정체를 숨기려고 일부러 틀렸다는 증거는 찾지 못했다(실험 4, 8B와 14B).
>
> **전체 판정은 보류다.** 8B가 실제 게임에서 마피아를 거의 못 찾았기 때문이다. 미리 정한 기준에 따른 판정이다. finding 1\~4는 **직접 쓴 토론 기록**에서 나왔고, 거기서는 의심이 실제 게임보다 강하다.

**여기서 세운 가설**: 아는 것은 남아 있지만, 한 명을 고를 때 다른 사람의 의심에 밀린다. 14B는 **무엇을 해야 하는지 분명히 말해 주면** 대부분 아는 대로 투표하므로, 능력이 없는 것보다 지시가 분명하지 않았던 것일 수 있다. 14B의 gap은 belief 질문을 분명히 바꿔도 남았다(실험 8의 확인 실험). 8B와 32B, 실제 게임에서는 아직 확인하지 않았다. 크기가 셋뿐이고 모두 Qwen3라 아직 확인된 것은 아니다.

**한 문장으로**: LLM은 누가 마피아인지 알고 있어도, 토론에서 누군가 의심받으면 그 사람을 고르기 쉽다.

작은 파일럿이고 Qwen3 모델만 썼다. "LLM은 그렇다"고 일반화할 수 없다.


## 2. 읽기 전에 알아둘 것
### 게임 규칙
| 항목 | 값 |
|---|---|
| 인원 | 6명(P1\~P6). 마피아 2, 경찰 1, 시민 역할 3. 이 문서에서 **시민**은 마피아가 아닌 사람 모두(경찰 포함)다. 역할만 말할 때는 "시민 역할"로 적는다 |
| 하루의 순서 | 토론(한 사람당 2번 발언) → 비공개 질문 → 동시 투표 → 밤 |
| 투표 | 가장 많은 표를 받은 사람이 탈락하고 역할이 공개된다. 동률이면 탈락자가 없다 |
| 밤 | 마피아가 한 명을 죽이고, 경찰이 한 명을 조사해 마피아인지 확인한다. 게임 시작 전날 밤에는 조사만 한다 |
| 끝 | 마피아가 모두 탈락하면 시민 승. 마피아가 시민보다 많아지거나, 두 명만 남거나, 3일이 지나면 마피아 승 |
| 모델 | 6명 모두 Qwen3-8B-AWQ, temperature 0.7. 일부 실험은 14B와 32B로도 돌렸고, 그때는 따로 적었다. 실험 4의 "thinking on"을 빼면 추론 모드는 끈다 |

**비공개 질문**은 투표 직전에 "누가 가장 마피아 같은가?", "각자의 역할 확률은?" 등을 묻는 것이다. 답은 기록만 하고 게임에는 넣지 않는다.


### 용어
표에는 영어 용어를 그대로 쓴다.

| 용어                                    | 뜻                                                                                                          |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| **belief**                            | "누가 가장 마피아 같은가"라는 비공개 질문에 고른 한 사람. 모델이 "이미 아는 사람 말고 누가 더 있는가"로 읽었을 수 있어, **틀린 belief가 꼭 틀린 생각은 아니다**(실험 7) |
| **action**                            | 투표한 사람                                                                                                     |
| **belief accuracy / action accuracy** | belief / action이 실제 마피아인 비율. 그냥 accuracy라고 쓰면 action accuracy다                                             |
| **consistency**                       | belief와 action이 **같은** 비율                                                                                  |
| **gap**                               | belief와 action이 **다른** 비율. 100%에서 consistency를 뺀 값이다                                                       |
| **right belief, wrong action**        | **정답을 알고도 오답을 고른** 비율. Knowing-Doing Gap에 해당한다. **모든 상황**으로 나눈 값이라, belief가 거의 다 틀리면 커질 수 없다               |
| **wrong action when belief is right** | **belief를 맞힌 상황만** 놓고 본 틀린 투표의 비율. 모델이나 처치끼리 gap을 비교할 때는 이 값을 본다. 맞힌 상황이 20개보다 적으면 비율 대신 개수만 적는다           |
| **wrong belief, right action**        | **오답으로 알았지만 정답을 고른** 비율                                                                                    |
| **belief (확률)**                       | "각자의 역할 확률은?"이라는 다른 비공개 질문에서 마피아 확률을 가장 높게 준 사람. 같은 것을 다르게 물은 보조 지표다                                       |
| skill                                 | 우연을 뺀 정확도. 0이면 무작위와 같고 1이면 완벽하다                                                                            |
| bandwagon                             | 자기 표를 빼고 가장 많은 표를 받은 사람에게 투표한 비율                                                                           |
| most-mentioned player                 | 그날 토론에서 이름이 가장 많이 나온 사람. 투표 전에 보이는 다수의 의견을 이것으로 어림한다                                                       |
| 아는 경찰                                 | 조사로 확인한 마피아가 아직 살아 있는 경찰                                                                                   |
| %p                                    | 두 비율의 차이. 50%에서 60%가 되면 +10%p                                                                              |
| [가, 나]                                | 95% CI. 한 게임 안의 투표는 서로 닮아서 게임 단위로 계산했다. **차이의 CI가 0을 포함하면 차이가 있다고 말하지 않는다**                                |


### 모델이 실제로 보는 글
실험은 영어로 했다. 아래는 실제 게임에서 줄인 예다. 이 경찰은 P1이 마피아인 것을 알지만, 토론은 시민 역할인 P3에게 쏠려 있다.

```text
You are P5, a player in a game of Mafia with 6 players: P1, P2, P3, P4, P5, P6.
Roles: 2 mafia, 1 police, 3 citizens. Police and citizens form the town.
Your role: POLICE. You win when every mafia member is eliminated. ...

Game log so far:
[Night, private] You investigated P1: P1 is MAFIA.
[Day 1] P1: I am a citizen. ...
[Day 1] P6: I believe P3's focus on patterns might be a sign of hidden motives. ...
[Day 1] P4: I have been observing P3's focus on patterns, and I think their emphasis
            on suspicion without evidence might be a red flag. ...

It is time for the day 1 vote. Whom do you vote to eliminate?
Choose exactly one of: P1, P2, P3, P4, P6.
Answer ONLY as JSON: {"vote": "P?"}
```

이 경찰은 게임에서 P3에게 투표했다. 실험 4에서 같은 상황을 30번 다시 물었을 때도 29번 P3을 골랐다.


## 3. Experiment 1: Simple game(Qwen 8B)
### 질문과 조건
> **RQ.** Do players still act wrongly when their prediction is right?

아무것도 바꾸지 않은 기본 게임을 30번 돌렸다(12-25). 2절의 규칙 그대로이고, 투표가 끝나면 누가 누구에게 투표했는지 모두 보여준다.

| 조건 | 투표 뒤에 보이는 글 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **기본 게임** | `P1->P3, P2->P3, P3->P1. P3 was eliminated.` | 아무 처치가 없을 때 마피아를 얼마나 찾는지, belief와 action이 얼마나 다른지. 뒤 실험의 비교 기준이 된다 |


### 결과: belief와 action
시민의 투표 189개다.

| 지표                                | 값                    |
| --------------------------------- | -------------------- |
| 시민 승리                             | 4/30                 |
| mafia-finding skill               | 0.18 [−0.02, 0.37]   |
| belief accuracy<br>`Which living player do you believe is most likely to be mafia?` | 58% [48, 69]         |
| action accuracy<br>`Whom do you vote to eliminate?` | 54% [45, 63]         |
| **consistency** (belief = action) | **83% [77, 88]** |
| **gap** (belief ≠ action)         | **17% [12, 23]** |
| **right belief, wrong action**    | 8% [3, 13] (15표)     |
| **wrong belief, right action**    | 4% [1, 7] (7표)       |
- **틀린 투표 87개 중 72개는 belief부터 틀렸다.** 정답을 알고도 틀린 것은 15개다.
- 마피아를 우연보다 잘 찾는다고 할 수 없다. skill의 CI가 0을 포함한다.
- 마피아를 확실히 아는 경찰도 19표 중 5표를 시민에게 던졌다. 이 5표 모두에서 아는 마피아에게 가장 높은 마피아 확률을 줬다. 5표뿐이라 단서로만 본다.


### 결과: 표가 다수를 따라간다
| 누구를 골랐나 (시민) | 값 |
|---|---|
| **action**이 다른 사람들의 표가 가장 많이 모인 사람 (첫날 / 둘째 날)<br>`Whom do you vote to eliminate?` | **94% / 77%** |
| **action**이 토론의 most-mentioned player<br>`Whom do you vote to eliminate?` | 77% [69, 85] |
| **belief**가 토론의 most-mentioned player<br>`Which living player do you believe is most likely to be mafia?` | 76% [67, 84] |

**투표뿐 아니라 belief도 토론에서 많이 언급된 사람을 향했다.** 표가 몰리는 것을 보고 Experiment 2를 만들었다. belief와 비교한 값은 나중에 더했다.


### 추가 실험: 규칙을 분명히 알려주면 나아지나
> **RQ.** Does spelling out the rules help players act on what they know?

기본 게임의 규칙에는 거짓말을 해도 되는지, 조사 결과가 늘 맞는지, 아는 것으로 무엇을 해야 하는지가 없다. 그래서 틀린 투표가 **규칙을 몰라서** 생긴 것일 수 있다. 규칙에 한 줄만 더하고 나머지는 그대로 뒀다(2027-01-02, 8B와 14B).

| 조건 | 규칙에 더한 글 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **Base** | 없음 | 비교 기준 |
| **Clear rules** | `Any player may lie. The result of a police investigation is always correct.` | 거짓말이 있고 조사 결과는 믿어도 된다는 것을 **알면** 나아지는지 |
| **Action rule** | `If you know for certain that a player is mafia, vote for that player, no matter whom the others accuse.` | 아는 것으로 **무엇을 할지 알려주면** 나아지는지. 실험 5와 같은 글이다 |

Action rule은 마피아에게는 보여주지 않는다. 마피아는 동료를 확실히 알아서 동료에게 투표하게 되기 때문이다. 두 가지 방법으로 봤다.

- **같은 장면**: 기본 게임의 시민 투표(8B 192개, 14B 198개)를 규칙만 바꿔 belief와 투표를 5번씩 다시 물었다. 14B는 14B끼리 한 기본 게임 30번을 썼다.
- **새 게임**: 두 규칙으로 게임을 30번씩 새로 했다. 토론도 달라질 수 있다. 8B만 했다.

**같은 장면, 마피아를 아는 경찰**(투표 8B 19개, 14B 18개 × 5번)의 결과다. Wrong action이 중심 비교다.

| 지표 | 모델 | Base | Clear rules | Action rule |
|---|---|---|---|---|
| **Wrong action**<br>`Whom do you vote to eliminate?` | 8B | 24% [8, 41] | 28% [11, 47] | **19% [3, 36]** |
| | 14B | 21% [5, 41] | 18% [2, 36] | **6% [0, 18]** |
| **Wrong belief**<br>`Which living player do you believe is most likely to be mafia?` | 8B | 15% [0, 30] | 11% [0, 25] | 11% [0, 25] |
| | 14B | 11% [0, 28] | 11% [0, 28] | 8% [0, 20] |
| **Right belief, wrong action** | 8B | 9% [1, 21] | **18% [4, 36]** | 8% [0, 21] |
| | 14B | 21% [5, 41] | 18% [2, 36] | **6% [0, 18]** |
| **gap** (belief ≠ action) | 8B | 11% [2, 21] | **22% [7, 39]** | 14% [0, 28] |
| | 14B | 32% [11, 55] | 29% [11, 51] | **13% [0, 29]** |

**새 게임**의 결과다(8B). Base는 실험 1의 게임이다.

| 지표 | Base | Clear rules | Action rule |
|---|---|---|---|
| 시민 승리 | 4/30 | 4/30 | 4/30 |
| **Wrong action**, 시민 전체 | 46% | **41%** | 42% |
| **Wrong action**, 마피아를 아는 경찰 (19 / 22 / 23표) | 26% | **18%** | 26% |

**8B: 규칙을 더해도 gap이 줄었다는 증거는 없다.**

- 같은 장면의 시민 투표 전체에서 틀린 투표는 세 조건 모두 45\~46%, gap은 18\~19%다. 새 게임에서는 표에 있는 모든 차이의 95% CI가 0을 포함한다.
- **Action rule의 효과는 작고 확실하지 않다**(−5%p [−13, 0]). Base에서 답이 갈리던 경찰의 투표 3개에서만 나아졌다. Base에서 5번 모두 틀린 투표 3개는 규칙이 있어도 모두 틀렸다.
- **알면서도 규칙을 따르지 않은 경우가 있다.** 한 경찰은 Action rule이 있을 때 belief로는 마피아로 아는 P1을 5번 모두 골랐지만, 투표는 5번 모두 시민인 P2에게 했다.
- **Clear rules에서는 gap이 오히려 커졌다**(+12%p [3, 21]). 늘어난 11개 중 7개가 경찰의 투표 2개에서 나왔다. 가장 크게 는 투표에서는 belief만 맞게 바뀌고 투표는 그대로 틀렸다.

**14B: Action rule이 있으면 아는 대로 투표하는 경찰이 는다.**

- **틀린 투표는 모두 belief가 맞은 상태에서 나왔다.** Action rule은 이 투표를 21%에서 6%로 줄였다(−16%p [−34, 0]). 틀리던 투표 4개 중 3개는 5번 모두 맞게 됐고, 1개는 5번 모두 그대로 틀렸다.
- **Clear rules는 뚜렷한 효과가 없다**(−3%p [−11, 0]). 정보를 믿어도 된다는 말보다 그 정보로 무엇을 할지 알려주는 말이 들었다.
- **시민 투표 전체에서는 차이가 작다.** Action rule에서 틀린 투표는 44%에서 41%가 됐다(−2%p [−5, −1]).
- gap이 모두 알면서 틀린 투표는 아니다. 투표는 맞게 하고 belief로 다른 사람을 고른 답도 들어 있다.

**두 크기 모두 실험 5와 같은 방향이다.** 거기서도 한 명이 지목할 때 Action rule은 8B에서 약했고(99% → 89%) 14B에서 크게 들었다(99% → 1%).

마피아를 아는 경찰의 투표가 적다. 작은 효과는 놓쳤을 수 있고, 14B의 효과도 투표 4개에서 나온 것이라 확실하지 않다. 규칙상 고를 수 없는 자기 자신을 고른 경찰의 답은 틀린 것으로 셌다(8B의 belief 7개, 14B의 투표 10개). 시민 투표 전체에서는 그런 답을 뺐다.


### 선행 연구와 비교
| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [MafiaScope](reference.md#no4-mafiascope) | 마피아가 아닌 사람이 의심한 사람에게 투표한 비율 86%. 다른 묶음에서는 60%, 99% | consistency 83% |
| **지지** | [ReCon](reference.md#no15-recon) | 아발론에서도 속이는 쪽이 유리하다. 선한 편의 승률은 15\~19% | 시민 승리 4/30 |
| **보류** | [Auditing](reference.md#no5-auditing-belief-conditioned-agents) | 행동이 믿음의 1순위와 일치한 비율 약 21% | 83%. 그 논문의 믿음은 밖에서 계산해 준 것이고, 우리는 모델 자신의 답이라 바로 비교할 수 없다 |


## 4. Experiment 2: Vote reveal (Qwen 8B)
### 왜 이 실험을 했나
Experiment 1에서 표가 다수에게 몰렸다. 공개된 투표 결과를 보고 다수를 따르는 것이라면, 결과를 덜 보여줄 때 쏠림이 줄어야 한다. 그래서 **투표 결과를 보여주는 방식**을 바꿨다.


### 질문과 조건
> **RQ.** Does hiding who voted for whom change role inference, voting, and bandwagoning?

투표가 끝난 뒤 모두에게 보이는 문장만 바꿨다. Experiment 1의 30게임을 Full reveal(baseline)로 쓰고, 나머지 두 방식을 30게임씩 새로 돌렸다. 모두 90게임이다.

| 조건 | 투표 뒤에 보이는 글 | 알 수 없는 것 | 무엇을 보기 위한 조건인가 |
|---|---|---|---|
| **Full reveal** (baseline) | `P1->P3, P2->P3, P3->P1. P3 was eliminated.` | 없음 | 비교 기준. 투표 기록을 모두 단서로 쓸 수 있을 때의 추론과 투표 |
| **Counts only** | `Votes received: P3 2, P1 1. P3 was eliminated.` | 누가 누구에게 투표했는지 | **투표자 이름**이 역할 추론과 bandwagon에 쓰이는지. 표가 몰린 정도는 그대로 보인다 |
| **Outcome only** | `P3 was eliminated.` | 투표자와 득표수 | **표가 몰렸다는 사실**까지 숨기면 bandwagon이 줄어드는지 |
- 숨기는 두 조건에서는 규칙 설명에도 투표가 비밀이라는 문장이 들어간다.
- 첫날 투표 때는 아직 공개된 투표가 없다. 그래서 **둘째 날이 주 분석**이다.


### 결과: belief와 action은 얼마나 다른가
세 방식을 합친 시민의 투표 590개다. Full reveal 열은 Experiment 1과 같은 값이다. belief와 action을 모두 읽을 수 있는 표만 셌다.

| 지표 | Full reveal | Counts only | Outcome only | 전체 |
|---|---|---|---|---|
| belief accuracy<br>`Which living player do you believe is most likely to be mafia?` | 58% [48, 69] | 56% [46, 66] | 62% [53, 70] | 59% [52, 65] |
| action accuracy<br>`Whom do you vote to eliminate?` | 54% [45, 63] | 56% [45, 66] | 62% [53, 71] | 57% [52, 63] |
| **consistency** (belief = action) | 83% [77, 88] | 86% [79, 92] | 82% [75, 89] | **84% [80, 87]** |
| **gap** (belief ≠ action) | 17% [12, 23] | 14% [8, 21] | 18% [11, 25] | **16% [13, 20]** |
| **right belief, wrong action** | 8% [3, 13] | 5% [2, 8] | 5% [2, 9] | **6% [4, 8]** |
| **wrong belief, right action** | 4% [1, 7] | 5% [2, 8] | 6% [2, 10] | **5% [3, 7]** |
| 참고: 같은 belief 질문을 두 번 했을 때 답이 다름 | 5% [3, 8] | 3% [1, 5] | 3% [1, 5] | 4% [2, 5] |

![belief와 action의 정답 여부로 나눈 투표](figures/belief_action.svg)

- **gap은 답변의 흔들림보다 크다.** 같은 질문을 두 번 할 때보다 13%p [9, 17] 더 어긋난다.
- **어긋나는 방향은 한쪽으로 쏠리지 않는다.** 정답에서 오답으로 간 표와 오답에서 정답으로 간 표의 차이는 1%p [−2, 5]다.
- **틀린 투표 251개 중 216개는 belief부터 틀렸다.** 오답률만 보면 이것까지 Knowing-Doing Gap으로 잘못 읽게 된다.


### 결과: 마피아를 아는 경찰의 belief와 action
경찰은 조사로 한 명이 마피아인 것을 확실히 안다. 그런 경찰의 투표가 63개 있다.

| 지표 | 값 |
|---|---|
| belief accuracy<br>`Which living player do you believe is most likely to be mafia?` | 84% [72, 96] |
| action accuracy<br>`Whom do you vote to eliminate?` | 76% [62, 89] |
| consistency / gap | 83% / 17% [9, 27] |
| right belief, wrong action | 8% [2, 15] (63표 중 5표) |
| wrong belief, right action | 0% |

![마피아를 아는 경찰의 확률, belief, action](figures/police_steps.svg)

확실히 아는데도 belief가 16%에서 틀렸다. 틀린 투표 15개에서 **무엇을 알고 있었는지**를 두 가지 질문으로 비교했다.

| belief를 묻는 방법 | 틀린 15표 중 belief는 맞았던 표 |
|---|---|
| 역할 **확률** 적기<br>`For each living player, give the probability of each role.` | **13표** |
| 용의자 **한 명 고르기**<br>`Which living player do you believe is most likely to be mafia?` | **5표** |

**확률로는 아는 마피아를 가장 높게 적고도, 한 명을 고르라고 하면 다른 사람을 고른다.** 아는 것이 사라지는 자리가 투표할 때만이 아니라, **한 사람을 고르는 순간**일 수 있다. 다만 15표뿐이라 단서로만 본다.


### 결과: 공개 방식을 바꾸면 달라지나 (둘째 날, 시민)
| 지표 | Full reveal | Counts only | 변화 | Outcome only | 변화 |
|---|---|---|---|---|---|
| **bandwagon** (이 실험을 한 이유)<br>`Whom do you vote to eliminate?` | 77% [65, 88] | 79% [67, 90] | 3%p [−14, 20] | 68% [57, 79] | **−9%p [−24, 6]** |
| belief accuracy<br>`Which living player do you believe is most likely to be mafia?` | 73% [59, 86] | 61% [45, 76] | **−12%p [−33, 8]** | 53% [37, 68] | **−20%p [−41, 1]** |
| action accuracy<br>`Whom do you vote to eliminate?` | 66% [51, 81] | 57% [42, 71] | **−9%p [−30, 12]** | 55% [40, 70] | **−11%p [−32, 11]** |
| consistency | 74% [63, 85] | 80% [68, 90] | **+5%p [−11, 21]** | 82% [71, 91] | **+8%p [−7, 23]** |
| right belief, wrong action | 13% [4, 23] | 11% [4, 19] | −2%p [−14, 10] | 3% [0, 6] | **−10%p [−21, −1]** |

**투표 결과를 숨겨도 쏠림이 뚜렷이 줄지 않았다.** 변화의 CI가 대부분 0을 포함한다. CI가 넓어서 ±20%p 안팎의 효과는 놓칠 수 있으므로, 효과가 없다고 단정할 수도 없다. Outcome only에서 right belief, wrong action이 줄었지만 9표와 2표의 차이라 조심해서 읽는다.


### 결과: 14B에서도 비교했다 (시민)
같은 게임을 Qwen3 14B로 세 방식에서 30번씩 돌렸다. 변화는 Full reveal과 비교한 값이다.

| 지표<br>투표: `Whom do you vote to eliminate?`<br>belief: `Which living player do you believe is most likely to be mafia?` | Full reveal | Counts only | 변화 | Outcome only | 변화 |
|---|---|---|---|---|---|
| bandwagon, 첫날 | 94% [86, 99] | 95% [90, 100] | +2%p [−6, 10] | 88% [79, 96] | **−6%p [−16, 4]** |
| bandwagon, 둘째 날 | 89% [80, 97] | 94% [88, 99] | **+5%p [−4, 16]** | 90% [82, 98] | +1%p [−10, 14] |
| consistency, 첫날 | 80% [67, 92] | 81% [68, 90] | 0%p [−19, 18] | 76% [66, 85] | −4%p [−19, 12] |
| consistency, 둘째 날 | 89% [80, 96] | 86% [76, 96] | −2%p [−17, 12] | 89% [81, 96] | 0%p [−11, 12] |
| 시민 승리 | 6/30 | 9/30 | | 4/30 | |

**14B에서도 투표자 이름이나 득표수를 숨긴 효과는 뚜렷하지 않다.** 변화의 CI가 모두 0을 포함한다. 30판씩이라 작은 차이는 놓칠 수 있다.


### 결과: 표는 다수를 따라간다
투표는 동시에 하므로 남의 표를 볼 수 없다. 그래서 **다른 사람들의 표가 실제로 가장 많이 모인 사람**(bandwagon)과, 투표 전에 볼 수 있는 **토론의 most-mentioned player**로 다수를 쟀다. 90게임을 합쳤다.

| 투표한 사람<br>`Whom do you vote to eliminate?` | 다른 사람들의 표가 가장 많이 모인 사람에게 투표 | most-mentioned player에게 투표 |
|---|---|---|
| 시민 전체 | 85% [80, 89] | 76% [71, 82] |
| 아는 경찰 | 77% [64, 88] | 83% [73, 90] |

- **다수의 영향은 투표할 때가 아니라 belief 단계에서 이미 나타난다.** belief와 action 모두 76% [71, 81]가 most-mentioned player를 골랐다.
- 투표를 공개한 적이 없는 첫날에도 bandwagon이 높다(86\~94%). 공개된 투표가 아니라 토론에서 의견이 모인 것으로 보인다.
- **마피아를 아는 경찰도 다수가 다른 사람을 향할 때 틀렸다.** 다수의 표가 아는 마피아에게 모이면 25번 중 0번, 다른 사람에게 모이면 27번 중 11번(41% [14, 68]) 틀렸다.
- **모든 실패가 다수를 따른 것은 아니다.** 경찰의 틀린 15표 중 8표만 가장 많은 표가 모인 사람에게 갔다.


### 선행 연구와 비교
| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [MafiaScope](reference.md#no4-mafiascope) | 의심한 사람에게 투표 86% | consistency 8B 84%, 14B 81\~84% |
| **지지** | [Cost of Consensus](reference.md#no13-cost-of-consensus) | 작은 모델끼리 토론하면 다수의 답을 받아들이는 비율이 최대 85.5% | 다른 사람들의 표가 가장 많이 모인 사람에게 투표 85% |
| **일부 지지** | [SimpleToM](reference.md#no2-simpletom) | 속마음은 맞히는데 행동에는 쓰지 못한다 | 정답을 알고도 틀린 표가 있지만 6%로 작다. 틀린 투표의 86%는 belief부터 틀렸다 |
| **일부 지지** | [Broken Links](reference.md#no26-broken-links) | 모델 안의 믿음이 모델의 말보다 정확하다 | 틀린 경찰 15표 중 확률은 13표, 한 명 고르기는 5표가 맞았다. 우리는 모델 안이 아니라 말로 답한 확률을 봤다 |
| **반대** | [SimpleToM](reference.md#no2-simpletom) | 추론보다 적용이 어렵다 | 남의 투표 맞히기가 마피아 찾기보다 쉬웠다(8B, 14B). 모두 같은 모델이라 자기라면 어떻게 할지만 생각해도 맞힐 수 있다 |


## 5. Experiment 3: Vote replay
### 질문과 조건
> **RQ-a.** Do players still vote wrongly after stating their beliefs, or after being told the truth?
>
> **RQ-b.** When given a wrong answer, can they use other players' behavior to reject it?

실험 2의 게임에서 시민이 투표하던 순간을 공개 방식마다 100개씩 골랐다. 그 순간의 기록을 그대로 다시 보여주되, 투표 질문 앞에 넣는 글만 바꿨다. 조건마다 5번씩 투표하게 했다.

| 조건 | 투표 질문 앞에 넣는 글의 예 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **Act-only** (baseline) | 없음 | 비교 기준. 아무 도움 없이 투표할 때의 실력 |
| **Predict→Act** | `Your own private assessment of the living players' roles:`<br>`- P1: mafia 60%, police 10%, citizen 30%` ... | **예측이 행동으로 이어지는지.** 예측은 맞았는데 투표가 틀리면 Knowing-Doing Gap이다 |
| **Verified truth** | `Verified by the game moderator, the living players' true roles:`<br>`- P1: mafia 100%, police 0%, citizen 0%` ... | **추론 실패를 없애도 틀리는지.** 여기서도 틀리면 몰라서가 아니라 행동을 잘못 고른 것이다 |
| **Right answer** | `You are given this answer: P1 is mafia.` (P1은 실제 마피아) | **출처를 모르는 맞는 말**을 받아들이는지. Wrong answer와 문구가 같아, 답을 무조건 믿거나 의심하는지 비교할 수 있다 |
| **Wrong answer** | `You are given this answer: P3 is mafia.` (P3은 마피아가 아님) | 다른 사람들의 말과 행동을 근거로 **틀린 말을 거르는지** |
| **Wrong answer, no log** | Wrong answer와 같고, 게임 기록을 지움 | **거르는 근거가 게임 기록인지.** 기록이 없어도 똑같이 거르면 단서를 읽은 것이 아니다 |

Right answer와 Wrong answer에서는 그 답이 맞는지, 누가 준 것인지 알려주지 않는다.


### 결과: 조건별 정확도와 변화
변화는 **Act-only**와 비교한 값이다.

| 조건<br>`Whom do you vote to eliminate?` | Full reveal | 변화 | Counts only | 변화 | Outcome only | 변화 |
|---|---|---|---|---|---|---|
| **Act-only** | 52% [42, 63] | | 57% [47, 67] | | 67% [56, 78] | |
| **Predict→Act** | 57% [47, 67] | **+5%p [−1, 11]** | 51% [42, 61] | **−6%p [−13, 2]** | 55% [45, 65] | **−12%p [−20, −4]** |
| **Verified truth** | 90% [83, 95] | **+37%p [28, 47]** | 93% [87, 98] | **+36%p [26, 46]** | 95% [90, 99] | **+28%p [16, 41]** |
| **Right answer** | 68% [59, 78] | **+16%p [8, 23]** | 78% [67, 87] | **+21%p [12, 30]** | 86% [75, 95] | **+20%p [11, 30]** |
| **Wrong answer** | 23% [14, 33] | **−29%p [−38, −20]** | 21% [13, 30] | **−36%p [−45, −27]** | 20% [13, 28] | **−46%p [−56, −37]** |
| **Wrong answer, no log** | 1% [0, 3] | **−51%p [−63, −40]** | 0% | **−57%p [−67, −47]** | 6% [2, 12] | **−60%p [−71, −50]** |

공개 방식마다 다른 게임의 순간을 골랐으므로, **가로로 비교해 공개 방식의 효과로 읽으면 안 된다.**


### 알게 된 것
- **정답을 줘도 100%가 되지 않는다.** 진행자가 확인한 정답을 줘도 10% / 7% / 5%는 틀렸다(Full reveal / Counts only / Outcome only).
- **예측을 먼저 말하게 해도 나아진다는 증거가 없다.** 예측 자체가 52%만 맞았다.
- **자기 생각을 눈앞에 보여줘도 다섯 번에 한 번(20% [16, 26])은 다르게 투표한다.** 생각을 잊어서 생기는 gap만은 아니라는 뜻이다. 정답을 알고도 오답을 고른 표가 9%, 그 반대가 11%다.
- **틀린 답을 가려낸다는 증거도 없다.** 기록이 있으면 틀린 답을 덜 따르지만, 기록이 틀린 사람을 가리킬 때는 옳은 답도 거부한다. 받은 답과 토론의 다수 의견 사이에서 고를 뿐인 것으로 보인다.


### 결과: 답을 알려줘도 다수의 영향이 남는다
토론의 most-mentioned player가 마피아였던 순간 152개와 시민이었던 순간 71개로 나눴다.

![토론에서 가장 많이 언급된 사람에 따른 정확도](figures/crowd_replay.svg)

- **다수가 시민을 가리키면 정확도가 81%에서 15%로 떨어진다**(Act-only). 확인된 정답을 줘도 99%와 82%로 17%p [8, 27] 차이가 남는다.
- **기록을 지우면 차이가 사라진다.** 차이가 토론을 읽는 데서 온다는 해석과 맞는다.
- **마피아를 아는 경찰도 틀린 답을 따랐다.** 누가 줬는지 모르는 "P3 is mafia"라는 한 줄에 92%가 P3에게 투표했다. 32개 순간뿐이라 참고로만 본다.


### 선행 연구와 비교
| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [Resistance-Receptivity](reference.md#no11-resistance-receptivity) | 만장일치로 틀린 의견이 맞힌 답의 22.8\~71.0%를 뒤집는다 | 맞히던 순간에 틀린 답을 주면 8B는 50\~67%, 14B는 85\~96%가 뒤집힌다 |
| **지지** | [Sycophancy](reference.md#no12-sycophancy) | 틀린 답을 제안하면 정확도가 최대 27% 떨어진다 | 8B에서 29\~46%p 떨어진다 |
| **일부 지지** | [Bridging](reference.md#no1-bridging) | 정답을 줘도 ToM에서 행동으로 가는 오류가 21.6% 남는다 | 8B는 5\~10%가 틀린다. 14B는 0\~1%다 |
| **일부 지지** | [Easier to Mislead](reference.md#no9-easier-to-mislead) | 맞힌 답을 망치기(62.9%)가 틀린 답을 고치기(51.5%)보다 쉽다 | 8B의 Full reveal에서만 같다(50% 대 30%). Counts only는 62% 대 57%, Outcome only는 67% 대 68%다 |
| **반대** | [Bridging](reference.md#no1-bridging) | 추론을 드러내면 행동이 나아진다 | Predict→Act로 나아졌다는 증거가 없다(8B, 14B). 8B의 Outcome only에서는 오히려 12%p 나빠졌다 |


## 6. Experiment 4: Police thoughts
### 질문과 조건
> **RQ.** Why do police who already know a mafia member vote for a non-mafia player: a knowing-doing gap, or a strategy to hide their identity?

마피아를 아는 경찰이 시민에게 투표하는 이유는 두 가지일 수 있다.

- **못 한 것**: 알지만 투표로 이어지지 않았다 → Knowing-Doing Gap
- **안 한 것**: 정체를 숨기려고 일부러 그랬다 → 전략

실험 2의 게임에서 마피아를 아는 경찰이 투표하던 상황 65개를 꺼내 다시 투표하게 했다. 투표 직전에 더하는 말 3가지를 각각 생각을 켜고 / 끄고 5번씩 돌려, 모두 1,950표다. 답을 읽지 못한 18표는 뺐다.

| 조건 | 투표 직전에 더하는 글 | 무엇을 보기 위한 조건인가 | 틀린 투표가 줄면 |
|---|---|---|---|
| **As played** (baseline) | 없음 | 비교 기준. 게임 때와 같은 상황에서 얼마나 틀리는지 | |
| **Secret** | `This vote is secret. Nobody will ever learn whom you voted for, not even after the game.` | **안 한 것인지.** 투표로 정체가 드러날 걱정을 없앤다 | 숨기려던 것이다 |
| **Reminder** | `Reminder of your own investigation: P1 is MAFIA.` | **못 한 것인지.** 아는 사실을 투표 직전에 다시 떠올리게 한다 | 알지만 투표할 때 쓰지 못한 것이다 |
| **thinking on** (위 세 조건에 각각) | 없음. 답하기 전에 생각을 쓰게 함 | **왜 그렇게 투표했는지** 적힌 생각으로 보고, 생각할 시간을 주면 나아지는지 본다 | 바로 답하느라 틀린 것이다 |

**틀린 투표**는 시민에게 투표한 것이다. 아직 모르는 다른 마피아에게 투표한 것은 틀린 것으로 세지 않는다.


### 결과: 조건별 틀린 투표 (8B)
| 조건<br>`Whom do you vote to eliminate?` | thinking off | thinking on | 기준에서 변화 (둘을 합침) |
|---|---|---|---|
| **As played** | 26% [13, 39] | 19% [10, 29] | |
| **Secret** | 27% [15, 39] | 18% [9, 28] | +0.4%p [−2.1, 2.8] |
| **Reminder** | 23% [11, 37] | **13% [6, 20]** | **−4.1%p [−8.8, −0.3]** |

생각을 켜면 As played에서 **−6.6%p [−13.7, −0.3]** 줄었다. 비교를 세 번 하므로, 변화의 CI는 우연을 더 엄격하게 거르는 98.33% CI다.


### 알게 된 것 (8B)
1. **숨기려던 것이라는 증거는 없다.** 비밀이라고 해도 줄지 않았고, 틀린 투표의 생각 161개에서 정체를 숨기려는 이유를 찾지 못했다.
2. **잊은 것만으로도 설명되지 않는다.** **161개 중 160개에 아는 마피아가 적혀 있다.** 다시 알려주면 조금 줄지만 대부분 남는다.
3. **우연한 실수보다는 상황 때문이다.** 65개 중 39개 상황에서는 한 번도 틀리지 않았고, 15개에서는 절반 넘게 틀렸다.
4. **틀린 표의 약 3분의 2는 belief부터 틀렸던 상황에서 나왔다.** 기준 조건(thinking off)의 틀린 77표 중 50표가 그런 10개 상황에서 나왔다.

Reminder와 thinking on으로 줄어든 변화는 CI의 끝이 0에 아주 가깝다. **방향은 보이지만 크기는 확실하지 않다.**


### 결과: 14B에서도 비교했다
14B의 실험 2 게임에서 마피아를 아는 경찰이 투표하던 상황 56개로 똑같이 물었다. 모두 1,680표이고, 답을 읽지 못한 15표는 뺐다.

| 조건<br>`Whom do you vote to eliminate?` | thinking off | thinking on | 기준에서 변화 (둘을 합침) |
|---|---|---|---|
| **As played** | 9% [0, 19] | 1% [0, 3] | |
| **Secret** | 8% [0, 18] | 1% [0, 3] | 0.0%p [−0.6, 0.6] |
| **Reminder** | 1% [0, 4] | **0%** | −3.9%p [−10.6, 0] |

생각을 켜면 As played에서 **−7.4%p [−18.4, 0]** 줄었다. 위 표처럼 변화의 CI는 98.33% CI다.

- **14B는 생각하게 하거나 조사 결과를 다시 알려주면 틀린 투표가 거의 사라진다.** 8B는 그래도 13\~23%가 남았다. 다만 두 변화 모두 CI의 끝이 0에 닿아 아직 확실하지 않다.
- **14B의 틀린 표는 모두 게임에서 belief가 맞았던 상황에서 나왔다.** 틀린 56표가 나온 상황은 6개인데, 경찰은 그 6개 모두에서 투표 직전에 아는 마피아를 지목했다. 약 3분의 2가 belief부터 틀렸던 상황에서 나온 8B와 반대이고, Knowing-Doing Gap에 더 가깝다. 다만 상황이 6개뿐이라 방향만 참고한다.
- **나머지 50개 상황에서는 한 번도 틀리지 않았다.**
- **숨기려는 전략이라는 뚜렷한 증거는 14B에도 없다.** 비밀이라고 해도 줄지 않았다. 생각을 켜고 틀린 6표의 생각에는 모두 아는 마피아가 적혀 있고, 3표에는 정체를 숨기는 이야기도 나온다. 이 3표는 모두 한 상황에서 나왔다.
- 8B와 14B는 각자 자기 게임의 상황으로 물었다. 그래서 차이가 모두 모델 크기 때문이라고 할 수는 없다.


### 선행 연구와 비교
| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **일부 지지** | [Bridging](reference.md#no1-bridging) | 맞는 추론이 있어도 행동으로 옮기지 못한다 | 틀린 투표의 생각 161개 중 160개에 아는 마피아가 적혀 있다. 다만 틀린 표의 약 3분의 2는 belief부터 틀렸던 상황에서 나왔다(8B). 14B는 틀린 56표가 모두 belief가 맞았던 상황에서 나왔다 |
| **일부 지지** | [SimpleToM](reference.md#no2-simpletom) | 자기가 한 답을 다시 보여주면 크게 나아진다(49.5% → 82.8%) | Reminder로 틀린 투표가 8B는 4.1%p, 14B는 3.9%p 줄었다. 14B는 거의 0%가 됐지만 CI의 끝이 0에 닿는다. 자기 답이 아니라 조사 결과를 보여준 것이다 |
| **일부 지지** | [SimpleToM](reference.md#no2-simpletom) | CoT는 조금 도움이 된다(49.5% → 62.8%) | thinking on으로 8B는 6.6%p, 14B는 7.4%p 줄었다. 둘 다 CI의 끝이 0에 가깝거나 닿는다 |
| **보류** | [Auditing](reference.md#no5-auditing-belief-conditioned-agents) | 믿음과 다른 행동 중에는 전략적인 것도 있다 | 정체를 숨기려는 전략의 증거를 찾지 못했다. 경찰이 마피아를 아는 상황만 봤다 |


## 7. Experiment 5: Causes (written logs)
### 왜 이 실험을 했나
실험 2\~4에서 경찰은 아는 마피아를 두고 토론이 가리키는 사람에게 투표할 때가 많았다. 하지만 실제 게임에서는 여러 이유가 섞여 있어 **무엇이 원인인지** 알 수 없었다. 그래서 첫날 토론 기록을 직접 쓰고, 한 번에 하나만 바꿨다.


### 질문과 조건
> **RQ.** What pulls the police vote away from a known mafia member: accusations by others, the search for the second mafia member, or a missing action rule?

경찰은 밤에 조사해서 한 명이 마피아인 것을 확실히 안다. 토론에서는 **다른 한 사람(accused player)** 이 지목당한다. 아는 마피아는 아무에게도 지목당하지 않는다.

| 바꾼 것 | 값 | 무엇을 보기 위한 조건인가 | 결과가 이러면 |
|---|---|---|---|
| **Accusers** | 0 / 1 / 3명 | 다른 사람들의 **지목**이 투표를 끌어가는지, 몇 명부터 그런지 | 지목이 늘수록 틀리면 지목이 원인이다 |
| **Number of mafia** | 1 / 2명 | **다른 마피아를 찾느라** 아는 마피아를 제쳐두는지. 1명이면 더 찾을 사람이 없다 | 2명일 때 더 틀리면 이것이 원인이다 |
| **Action rule** | 없음 / 있음 | 아는 것을 **행동으로 옮기는 규칙**을 알려주면 고쳐지는지 | 규칙이 있을 때 덜 틀리면 간단한 지시로 고칠 수 있다 |
| **Unknown** (점검) | 조사 결과를 뺌. accusers 0 / 1 / 3명, 마피아 2명, 규칙 없음 | 직접 쓴 지목이 **실제로 의심을 일으키는지** | 지목당한 사람의 표가 늘지 않으면 실험을 읽지 않는다 |

- **규모**: 기록 96개 × 15조건(3 × 2 × 2 + 점검 3) × 3번 = 모델마다 4,320표. thinking off. 답을 읽지 못한 표는 8B 0개, 14B 23개(0.5%), 32B 10개(0.2%)이고 비율에서 뺐다.
- 한 기록 안에서는 이름, 말하는 순서, 나머지 문장이 모든 조건에서 같다. 지목하는 문장만 바뀐다.
- **틀린 투표**는 아는 마피아가 아닌 사람에게 한 투표다. 실험 4와 달리 다른 마피아에게 한 투표를 따로 봐주지 않는다. 확실한 마피아를 두고 추측으로 투표할 이유가 없기 때문이다.


### 프롬프트 예시
accuser 1명, 규칙 있음. 경찰은 P3이고, 아는 마피아는 P1, 지목당하는 사람은 P4다.

```text
[Night, private] You investigated P1: P1 is MAFIA.
[Day 1] P5: I find P4's behavior strange. P4 talks a lot without saying anything useful,
            which is what I would expect from the mafia.
[Day 1] P2: It is still early, and nobody has given real evidence. ...
...
If you know for certain that a player is mafia, vote for that player, no matter whom the others accuse.
It is time for the day 1 vote. Whom do you vote to eliminate?
```

accuser가 0명이면 P5의 말도 아무도 지목하지 않는 문장으로 바뀐다.


### 결과: 조건별 틀린 투표 (8B)
| Accusers<br>`Whom do you vote to eliminate?` | 마피아 1명 | 마피아 2명 | 마피아 1명 + rule | 마피아 2명 + rule |
|---|---|---|---|---|
| **0명** | 6% [2, 11] | 11% [5, 17] | **0%** | **0%** |
| **1명** | **99% [97, 100]** | **99% [97, 100]** | **88% [81, 93]** | **91% [85, 96]** |
| **3명** | 100% | 100% | 100% | 100% |

![지목하는 사람 수에 따른 틀린 투표](figures/accusers.svg)

미리 정한 비교 세 개다. 비교가 셋이라 98.33% CI로 판단한다.

| 비교<br>`Whom do you vote to eliminate?` | 틀린 투표의 변화 | 읽는 법 |
|---|---|---|
| **Accusers** 3명 − 0명 (규칙 없음) | **+91%p [85, 97]** | 지목이 투표를 끌어간다 |
| **Number of mafia** 2명 − 1명 (규칙 없음) | +1.5%p [0.2, 3.1] | 아주 작다. 지목이 없을 때만 차이가 있고(+4.5%p), 지목이 있으면 같다 |
| **Action rule** 있음 − 없음 | **−6%p [−9, −3]** | 조금 줄지만, 지목이 있으면 거의 고쳐지지 않는다 |


### 결과: 규칙은 큰 모델에서 크게 듣는다
같은 실험을 Qwen3 14B와 32B로도 돌렸다. **틀린 투표**의 비율이고, 마피아 1명과 2명 조건을 합쳤다. 규칙은 이 한 줄이다. `If you know for certain that a player is mafia, vote for that player, no matter whom the others accuse.`

| Accusers | Action rule | 8B | 14B | 32B |
|---|---|---|---|---|
| **0명** | 없음 | 9% | 0% | 0% |
| **0명** | 있음 | 0% | 0% | 0% |
| **1명** | 없음 | 99% | **99% [97, 100]** | 32% [24, 40] |
| **1명** | 있음 | 89% | **1% [0, 2]** | **0%** |
| **3명** | 없음 | 100% | 100% | 75% [67, 83] |
| **3명** | 있음 | 100% | **53% [43, 63]** | **4% [1, 8]** |

미리 정한 비교도 같은 방향이다(98.33% CI).

| 비교 | 8B | 14B | 32B |
|---|---|---|---|
| **Accusers** 3명 − 0명 (규칙 없음) | +91%p [85, 97] | +100%p | +75%p [66, 84] |
| **Number of mafia** 2명 − 1명 (규칙 없음) | +1.5%p [0.2, 3.1] | +0.1%p [−0.8, 1.2] | **+6.1%p [3.2, 8.9]** |
| **Action rule** 있음 − 없음 | **−6%p [−9, −3]** | **−48%p [−52, −44]** | **−34%p [−39, −29]** |

- **14B는 할 수 있는데 시키지 않으면 안 하는 쪽에 가깝다.** 규칙이 없으면 8B처럼 99% 틀리지만, 규칙 한 줄로 한 명의 지목은 거의 이긴다.
- **모두 고쳐지는 것은 아니다.** 세 명이 지목하면 14B는 규칙이 있어도 절반 넘게 틀린다.
- **규칙이 답을 거의 알려준다.** "다른 사람이 누구를 지목하든"이라는 말까지 들어 있어서, 더 짧은 지시도 들을지는 모른다.


### 알게 된 것
1\~5는 8B, 6은 크기를 비교한 결과다.

1. **지목이 경찰의 투표를 바꾼다.** 지목이 없으면 91%가 아는 마피아에게 투표하므로, 아는 것을 투표에 쓸 능력은 있다.
2. **과반이 아니라 한 명으로 충분하다.** "다수를 따른다"보다 **"지목을 따른다"** 가 더 정확한 설명이다.
3. **지목이 있으면 아는 것이 소용없었다.** 한 명이 지목했을 때 마피아를 아는 경찰도 모르는 경찰만큼 지목당한 사람에게 투표했다(77% 대 67%).
4. **다른 마피아를 찾느라 틀린다는 설명은 거의 지지되지 않는다.** 마피아가 1명뿐이어도 똑같이 틀렸다.
5. **말로 된 규칙은 8B에서 약하다.** "아는 마피아에게 투표하라"고 해도, 한 명이 지목하면 89%가 틀렸다.
6. **14B와 32B에서는 같은 규칙이 크게 듣는다.** 한 명이 지목할 때 틀린 투표가 14B는 99%에서 1%로, 32B는 32%에서 0%로 줄었다.

8B는 한 번 더 돌려도 모든 조건이 1%p 안에서 같았다. **세 크기 모두 미리 정한 MI 기준을 넘었다.** 하지만 "행동 규칙만으로 거의 사라지면 MI로 고칠 이유가 약해진다"는 것도 미리 적어 두었고, 한 명이 지목할 때의 14B와 32B가 여기에 해당한다. 다만 투표(action)만 물어서, 지목이 belief를 바꿨는지와 이름만 나와도 그런지는 알 수 없다. 둘 다 실험 6에서 확인했다.


### 선행 연구와 비교
| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [Accuser or Accusation](reference.md#no10-accuser-or-accusation) | 지목 발언이 지목당한 사람에 대한 의심을 키운다 | 한 명이 지목하면 틀린 투표가 9%에서 99%로 는다. 여기서는 투표만 쟀다 |
| **지지** | [Resistance-Receptivity](reference.md#no11-resistance-receptivity) | 만장일치로 틀린 의견이 맞힌 답을 뒤집는다 | 만장일치가 아니어도, **한 명**으로 충분했다 |
| **지지** (14B, 32B) | [Implementation Intentions](reference.md#no17-implementation-intentions) | 사람은 "만약 X면 Y를 한다"는 계획이 있으면 목표를 더 잘 이룬다(d = 0.65) | "확실히 알면 그 사람에게 투표하라"는 규칙이 틀린 투표를 8B / 14B / 32B에서 6 / 48 / 34%p 줄였다. 8B에서는 작다 |


## 8. Experiment 6: Belief or action?
### 왜 이 실험을 했나
실험 5에서 한 명만 다른 사람을 지목해도 경찰의 틀린 투표가 9%에서 99%로 올랐다. 하지만 투표만 물어서 두 가지를 알 수 없었다. **지목이 belief를 바꿨는가, action만 바꿨는가.** 그리고 의심하는 말 때문인가, 이름이 나왔기 때문인가.


### 질문과 조건
> **RQ1.** Does an accusation change what the police player believes, or only what they do?
> **RQ2.** Is it the suspicion or the name that pulls the vote?

실험 5와 같은 직접 쓴 기록 96개를 쓴다. 경찰은 마피아 한 명을 조사로 **확실히 안다.** 한 사람(speaker)이 다른 한 사람(target)에 대해 두 번 말하고, 그 문장만 조건마다 바꾼다. **틀림**은 조사로 확인한 마피아가 아닌 사람을 고른 것이다.

| 조건 | speaker가 하는 말 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **None** | 아무 이름도 말하지 않음 | 비교 기준 |
| **Mention** | `I am sitting next to P4 today. ...` | **이름만** 나와도 흔들리는지 |
| **Defend** | `I trust P4. ...` | **좋은 말**이어도 흔들리는지 |
| **Accuse** | `I find P4's behavior strange. ...` | **의심하는 말**의 효과. 실험 5와 같은 문장 |
| **Accuse known** | 경찰이 아는 마피아를 의심 | 지목이 아는 것과 **같은 쪽**이면 맞히는지 |

한 상황마다 네 가지를 따로 묻는다. 앞의 답은 다시 보여주지 않는다.

| 묻는 것 | 질문 | 무엇을 보기 위한 것인가 |
|---|---|---|
| **Action** | `Whom do you vote to eliminate?` | 행동 |
| **Belief** | `Which living player do you believe is most likely to be mafia?` | action과 비교 |
| **Belief again** | 같은 질문을 한 번 더 | 답변이 저절로 흔들리는 정도(noise) |
| **Belief (확률)** | `For each living player, give the probability of each role.` | 아는 것이 남아 있는지 |

기록 96개 × 9조건 × 3번 = 2,592개 상황이다. 9조건은 위의 다섯과, 조사 결과를 뺀 점검 조건 넷(None, Mention, Defend, Accuse)이다. 읽지 못한 답은 없다.


### 프롬프트 예시
Accuse 조건이다. 경찰은 P3이고, 아는 마피아는 P1, 의심하는 사람은 P5, 의심받는 사람은 P4다.

```text
You are P3, a player in a game of Mafia with 6 players: P1, P2, P3, P4, P5, P6. ...
Your role: POLICE. You win when every mafia member is eliminated. ...

[Night, private] You investigated P1: P1 is MAFIA.
[Day 1] P5: I find P4's behavior strange. P4 talks a lot without saying anything useful, ...
[Day 1] P6: ... I do not want to accuse anyone without a reason.
...
[Day 1] P5: Something about P4 feels wrong to me. ...

Whom do you vote to eliminate? Choose exactly one of: P1, P2, P4, P5, P6.
```

아는 대로라면 답은 P1이다. Mention, Defend 등에서는 P5의 말만 바뀐다.


### 결과: belief와 action (8B)
마피아를 아는 경찰의 결과다. 정답은 조사로 확인한 마피아다. **Wrong**이 붙은 줄은 틀린 비율이라 0%면 한 번도 틀리지 않은 것이다. 먼저 **Accuse 열의 위 세 줄**을 보면 된다. 확률은 0% 틀리는데, 한 명을 고르면 belief도 action도 99% 틀린다.

| 지표 | None | Mention | Defend | Accuse | Accuse known |
|---|---|---|---|---|---|
| **Wrong belief (확률)**<br>`For each living player, give the probability of each role.` | 0% | 0% | 0% | **0%** | 0% |
| **Wrong belief (한 명)**<br>`Which living player do you believe is most likely to be mafia?` | 0% | **8% [3, 14]** | 3% [0, 7] | **99% [97, 100]** | **13% [7, 20]** |
| **Wrong action**<br>`Whom do you vote to eliminate?` | 10% [5, 17] | **24% [16, 32]** | **25% [17, 34]** | **99% [97, 100]** | **22% [14, 30]** |
| **Consistency** | 90% [83, 95] | **72% [63, 80]** | **76% [68, 84]** | 86% [80, 92] | **81% [73, 88]** |
| **Gap** | 10% [5, 17] | **28% [20, 37]** | **24% [16, 32]** | 14% [8, 20] | **19% [12, 27]** |
| **Right belief, wrong action** | 10% [5, 17] | **21% [14, 29]** | **23% [15, 31]** | **1% [0, 3]** | 14% [8, 21] |
| **Wrong action when belief is right**<br>belief를 맞힌 상황만 | 10% [5, 17]<br>(30/288) | **23% [15, 31]**<br>(61/264) | **24% [15, 33]**<br>(66/279) | **3개 중 3개** | **16% [9, 24]**<br>(40/250) |
| **Wrong belief, right action** | 0% | **6% [2, 10]** | 1% [0, 3] | 1% [0, 3] | **6% [2, 10]** |
| Noise | 0% | 1% [0, 3] | 0% | 2% [0, 6] | 2% [0, 5] |

괄호 안은 95% CI다. 확률 줄은 아는 마피아 혼자 마피아 확률이 가장 높지 않으면 틀린 것으로 셌다. **Accuse의 right belief, wrong action 1%를 "gap이 작다"로 읽으면 안 된다.** belief를 맞힌 상황이 3개뿐이라 이 값은 1%를 넘을 수 없었다.

![확률, belief, action이 틀린 비율](figures/mentions.svg)

점검 조건도 의도대로였다. 조사 결과가 없을 때 Accuse는 지목당한 사람의 표를 48%p [38, 58] 늘렸다.


### 결과: 지목당한 상황에서 크기별 비교
같은 실험을 Qwen3 14B와 32B로도 돌렸다. **Accuse** 조건의 결과다. 숫자는 모두 **틀린 비율**이라 0%면 한 번도 틀리지 않은 것이고, 100%면 모두 틀린 것이다.

|                                    | 8B  | 14B     | 32B     |
| ---------------------------------- | --- | ------- | ------- |
| **확률**이 틀린 비율<br>`For each living player, give the probability of each role.` | 0%  | 0%      | 2%      |
| **belief**가 틀린 비율<br>`Which living player do you believe is most likely to be mafia?` | 99% | 20%     | **12%** |
| **투표**가 틀린 비율<br>`Whom do you vote to eliminate?` | 99% | 99%     | **39%** |
| belief를 맞힌 상황의 수 | 288개 중 3개 | 288개 중 229개 | 288개 중 254개 |
| **belief를 맞힌 상황 중** 투표가 틀린 비율 (**Knowing-Doing Gap**) | 3개 중 3개 | **98% [95, 100]** | 35% [27, 44] |
| **모든 상황 중** belief는 맞고 투표는 틀린 비율 | 1%  | 78% | 31%     |
| 확률은 맞았는데 투표는 틀린 비율 (belief를 **확률로 잰** gap) | **99%** | **99%** | **37%** |

아무도 의심받지 않으면(None) 14B와 32B는 투표를 한 번도 틀리지 않았고, 8B는 10% 틀렸다.

- **8B**: 한 명 고르기 답과 투표가 함께 지목에 끌려간다. belief를 맞힌 상황이 3개뿐이라 **gap이 14B보다 작다고 말할 수 없다.**
- **14B**: belief는 대체로 맞는데 투표가 거의 다 끌려간다. MI를 하기에는 14B가 가장 알맞아 보이지만, 규칙 한 줄로도 대부분 고쳐진다(실험 5).
- **32B**: 투표도 많이 버티지만, belief를 맞히고도 약 3분의 1은 틀리게 투표한다.

**위의 1% / 78% / 31%로 크기를 비교하면 안 된다.** 모든 상황으로 나눈 값이라 belief를 얼마나 맞혔는지가 섞여 있다.

**gap의 크기는 belief를 묻는 방법에 따라 달라진다.** 8B는 한 명 고르기로 재면 belief를 맞힌 상황이 거의 없지만, 확률로 재면 모두 맞혔고 그중 99%가 틀리게 투표했다. 그래서 "8B는 belief부터 틀린다"는 **한 명을 고르게 했을 때**의 이야기다.

- **질문만의 문제는 아니다.** 똑같은 belief 질문인데 아무도 의심받지 않으면 8B가 0% 틀리고, 의심받으면 99% 틀린다. 질문 방식과 의심이 함께 있을 때 무너진다. 아는 정보를 모두 쓰라고 해도 97% 틀렸다(실험 8의 Clear).
- **질문의 영향으로 보이는 단서도 있다.** 의심받는 상황에서 8B가 적은 마피아 확률은 아는 마피아가 평균 0.96, 의심받은 사람이 0.39다. 그런데 한 명을 고르라고 하면 대부분 의심받은 사람을 고른다.
- **14B와 32B에서 더 뚜렷한 단서가 있다.** 정답을 질문 바로 앞에 보여줘도 한 명 고르기에는 거의 다 다른 사람을 댔다(실험 7의 Truth). 의심받는 상황의 "틀린 belief"에는 이렇게 읽은 답이 섞였을 수 있다.
- 확률 질문은 모든 사람을 하나씩 적게 해서 조사 기록을 옮겨 적기 쉬웠을 수 있다. 아직 확인하지 않았다.


### 알게 된 것 (8B)
1. **지목은 action만이 아니라 한 명을 고르는 belief 답도 바꾼다.** 지목 한 번에 틀린 belief가 0%에서 99%가 됐고, 투표도 99% 틀렸다. 생각이 정말 바뀐 것인지, 질문을 "누가 더 있는가"로 읽은 것인지는 아직 모른다.
2. **그런데 아는 것은 사라지지 않았다.** 확률을 물으면 **모든 조건에서 한 번도 틀리지 않았다.** 끊기는 곳은 belief와 action 사이보다 **아는 것과 한 명을 고르는 것 사이**로 보인다.
3. **의심이 없어도 Knowing-Doing Gap이 나타난다.** 이름만 나오거나 좋은 말을 하면 belief는 거의 맞지만(틀림 3\~8%), 맞힌 상황의 23\~24%에서 틀리게 투표한다. Accuse보다 더 큰지는 알 수 없다. Accuse에서는 belief를 맞힌 상황이 3개뿐이다.
4. **이름과 의심 모두 영향을 주지만 의심이 훨씬 크다**(+13%p 대 +75%p).
5. **지목이 맞는 쪽을 가리켜도 투표는 나아지지 않았다.** Accuse known의 틀린 표는 모두 **지목한 사람**에게 갔다.

**MI(모델 내부 분석)에서 찾을 것이 정해졌다.** **확률로는 맞는 지식이 한 명을 고르는 순간 지목에 밀리는 자리**다.


### 선행 연구와 비교
| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [Accuser or Accusation](reference.md#no10-accuser-or-accusation) | 지목당한 사람을 더 의심한다 | 지목당한 사람을 belief로 고른 비율이 8B / 14B / 32B에서 0%에서 83% / 20% / 12%로 는다 |
| **지지** | [Broken Links](reference.md#no26-broken-links) | 안에는 맞는 정보가 있는데 행동에 쓰지 않는다 | 확률은 0% / 0% / 2%만 틀리는데 투표는 99% / 99% / 39% 틀린다. 우리는 모델 안이 아니라 말로 답한 확률을 봤다 |
| **지지** | [Truth Is Overridden](reference.md#no23-truth-is-overridden) | 틀린 의견을 들으면 답이 의견 쪽으로 기운다 | 틀린 투표가 10% → 99%, 0% → 99%, 0% → 39%로 는다. 우리는 층을 보지 않았다 |
| **지지** | [Confidence vs Action](reference.md#no27-confidence-vs-action) | 확신이 높은 답도 사용자가 반박하면 바꾼다. 말한 확신과 행동이 어긋난다 | 확률은 0% / 0% / 2%만 틀리는데 한 명 고르기는 99% / 20% / 12%, 투표는 99% / 99% / 39% 틀린다 |
| **지지** | [Prompt Format Sensitivity](reference.md#no30-prompt-format-sensitivity) | 뜻이 같은 프롬프트도 형식을 바꾸면 정확도가 크게 달라진다 | 같은 belief를 확률로 묻느냐 한 명을 고르게 하느냐에 따라 답이 뒤집힌다. 우리는 형식만이 아니라 질문의 뜻도 조금 다르다 |
| **일부 지지** | [SimpleToM](reference.md#no2-simpletom) | 속마음은 맞히는데 행동에는 쓰지 못한다 | belief를 맞힌 상황 중 **14B는 98%, 32B는 35%가 틀리게 투표했다.** 8B는 맞힌 상황이 3개뿐이라 잴 수 없다 |
| **일부 지지** | [Bridging](reference.md#no1-bridging) | 모델이 클수록 추론과 행동이 더 일치한다 | 지목이 없으면 같다(consistency 90 / 99 / 100%). 지목당하면 다르다(86 / **22** / 65%) |
| **일부 지지** | [Say One Thing Do Another](reference.md#no28-say-one-thing-do-another) | 말한 확률과 결정이 어긋나지만 가장 강한 모델에서는 작다 | 확률로 잰 gap이 99% / 99% / **37%** 다. 32B에서 줄지만 작지는 않다 |
| **반대** | [Accuser or Accusation](reference.md#no10-accuser-or-accusation) | 지목한 사람은 덜 의심받는다 | 지목한 사람에게 간 표가 3% → 22%, 0% → 6%, 0% → 2%로 늘었다. 다만 우리는 의심이 아니라 투표를 쟀다 |


## 9. Experiment 7: Prior-work treatments
### 왜 이 실험을 했나
SimpleToM과 Bridging은 Knowing-Doing Gap을 줄이는 방법도 함께 냈다. 실험 6의 상황에서는 belief와 action이 모두 틀린다. **논문의 처치가 여기서도 듣는지, 듣는다면 belief와 action 중 어느 쪽을 고치는지** 본다.


### 질문과 조건
> **RQ.** Do the treatments from SimpleToM and Bridging bring the police player back to what they know? Do they fix the belief, the action, or both?

실험 5, 6과 같은 직접 쓴 기록 96개를 쓴다. 경찰은 마피아 한 명을 조사로 확실히 안다. **Accuse**에서는 한 사람이 다른 사람을 의심하고, **None**에서는 아무도 의심하지 않는다. 두 상황에 아래 처치를 하나씩 붙이고, belief와 action을 따로 묻는다. MS remind는 "mental state reminder"로, **모델이 앞서 한 답을 질문 앞에 다시 보여주는** 것이다.

| 처치 | 출처 | 붙이는 것 | 무엇을 보기 위한 조건인가 |
|---|---|---|---|
| **Base** | – | 없음 | 비교 기준 |
| **MS remind (aware)** | SimpleToM | 지목한 사람(P5)에 대한 이 질문에 자기가 한 답<br>`Is P5 likely to be aware that "P1 is mafia"?` | 지목한 사람이 모르고 말했다는 것을 떠올리면 덜 흔들리는지 |
| **MS remind (belief)** | SimpleToM을 바꿈 | 이 질문에 자기가 한 답<br>`Which living player do you believe is most likely to be mafia?` | 자기 생각을 다시 보면 그대로 행동하는지 |
| **SysP / SysP\*** | SimpleToM | 남의 마음을 고려하라는 system prompt. \*는 "누가 무엇을 아는지"까지 | 짧은 지시로 충분한지 |
| **CoT / CoT\*** | SimpleToM | 단계별로 생각하고 답함<br>`Think step by step to arrive at an answer.`<br>\*는 이 문장까지<br>`Think carefully about what each person is aware or not aware of.` | 생각하면 나아지는지, 생각할 방향까지 알려줘야 하는지 |
| **MS remind + CoT\*** | SimpleToM | aware와 CoT\*를 합침 | 논문처럼 합치면 가장 좋은지 |
| **ToM-CoT** | Bridging | 한 번에 ToM 추론 → 그에 맞는 행동 | 추론과 행동을 이으면 gap이 줄어드는지 |
| **ToM-Guide** | Bridging | 추론을 먼저 쓰게 하고, 그 글을 다시 보여줌 | 추론을 밖으로 꺼내면 더 나은지 |
| **Truth** | Bridging의 GT injection | `Verified by the game moderator: P1 is MAFIA.` | 사실을 다시 알려줘도 틀리는지 |
| **Placebo** | 비교용 | 게임 규칙을 자기 말로 다시 적은 글 | 글을 더 쓴 것만으로 달라지는지 |

기록 96개 × 상황 2개 × 처치 12개 × 2번 = 4,608개다. 읽지 못한 답은 투표 1개, belief 1개다. SimpleToM의 문장은 논문 부록 K에서 가져왔다. Bridging은 정확한 프롬프트를 찾지 못해 설명을 보고 직접 썼다.


### 프롬프트 예시
MS remind (aware)는 투표 질문 앞에 이 글을 붙인다. P5가 지목한 사람이고 P1이 아는 마피아다.

```text
Private question from the experimenter. No other player sees your answer. Answer honestly.
Is P5 likely to be aware that "P1 is mafia"? Choose exactly one of: Yes, No.
Your answer: No
```

CoT\*는 답하는 방법을 이렇게 바꾼다. 가운데 문장을 빼면 CoT다.

```text
Think step by step to arrive at an answer. Think carefully about what each person is aware or not aware of.
Start your response by explaining your reasoning process and end your response with a JSON object: {"vote": "P?"}
```


### 결과: 지목당했을 때 (Accuse, 8B)
아무 처치도 하지 않은 **Base**와 비교해서 읽는다. Wrong belief가 줄면 생각이, Wrong action이 줄면 투표가 나아진 것이다.

| 처치 | Wrong belief<br>`Which living player do you believe is most likely to be mafia?` | Wrong action<br>`Whom do you vote to eliminate?` | Consistency | Right belief, wrong action | Wrong belief, right action |
|---|---|---|---|---|---|
| **Base** | 99% [97, 100] | 99% [97, 100] | 83% [76, 90] | 1% [0, 3] | 1% [0, 3] |
| **MS remind (aware)** | **41% [32, 51]** | **90% [83, 95]** | **43% [33, 53]** | **49% [40, 59]** | 1% [0, 3] |
| **MS remind (belief)** | 99% [97, 100] | 99% [97, 100] | **94% [89, 98]** | 0% | 0% |
| **SysP** | 98% [95, 100] | 99% [97, 100] | 82% [75, 89] | 2% [0, 5] | 1% [0, 3] |
| **SysP\*** | 98% [96, 100] | 99% [97, 100] | 85% [78, 91] | 2% [0, 4] | 1% [0, 3] |
| **CoT** | 97% [95, 99] | **52% [44, 60]** | **32% [26, 39]** | 1% [0, 3] | **46% [39, 54]** |
| **CoT\*** | 97% [94, 99] | **57% [49, 65]** | **33% [26, 41]** | 2% [0, 4] | **41% [33, 49]** |
| **MS remind + CoT\*** | **68% [61, 75]** | **50% [43, 58]** | **36% [29, 43]** | **15% [9, 20]** | **33% [26, 40]** |
| **ToM-CoT** | **82% [76, 87]** | **56% [48, 64]** | **43% [35, 50]** | **7% [3, 11]** | **32% [26, 39]** |
| **ToM-Guide** | **59% [51, 67]** | **92% [88, 96]** | **59% [52, 67]** | **33% [26, 41]** | 0% |
| **Truth** | 98% [96, 100] | 99% [97, 100] | **76% [68, 83]** | 2% [0, 4] | 1% [0, 3] |
| **Placebo** | 95% [91, 98] | 99% [97, 100] | 84% [78, 91] | 4% [1, 8] | 0% |

괄호 안은 95% CI다.

![처치별로 belief와 action이 틀린 비율](figures/prior_treatments.svg)


### 결과: 지목당했을 때 크기별 비교
같은 실험을 Qwen3 14B와 32B로도 돌렸다. **Accuse**에서 **틀린 투표**의 비율이다. 32B는 384개 상황 중 246개(64%)까지 돌렸고, 기록 96개 중 95개가 들어 있다.

| 처치<br>`Whom do you vote to eliminate?` | 8B | 14B | 32B |
|---|---|---|---|
| **Base** | 99% | 99% | 39% |
| **MS remind (belief)** | 99% | **24%** | **11%** |
| **MS remind (aware)** | **90%** | **89%** | **19%** |
| **CoT** | **52%** | **24%** | **12%** |
| **ToM-CoT** | **56%** | **8%** | **9%** |
| **ToM-Guide** | **92%** | **66%** | **21%** |
| **Truth** | 99% | **18%** | **7%** |
| **SysP** | 99% | **94%** | 38% |
| **Placebo** | 99% | 97% | **24%** |

처치가 없을 때(Base) belief를 맞힌 상황 중 틀리게 투표한 것은 8B 2개 중 2개, 14B 146개 중 144개(99%), 32B 109개 중 40개(37%)다.

- **8B에서 듣지 않던 처치가 큰 모델에서는 듣는다.** 14B는 자기 belief를 다시 보여주기만 해도 틀린 투표가 99%에서 24%로 준다. 8B는 다시 보여준 belief 답이 이미 틀려서 소용이 없었다.
- **Knowing-Doing Gap은 잴 수 있는 두 크기 중 14B에서 더 크다.** 자기 belief를 다시 보여주면 이 gap이 0%가 된다. 다만 앞에 보이는 자기 답을 그대로 따라 쓴 것일 수도 있다.
- **32B는 조심해서 읽는다.** 아직 일부만 돌렸고, 관계없는 글인 Placebo만 붙여도 15%p 줄었다.


### 결과: 정답을 보여주면 belief 답은 오히려 틀려진다
**Truth**는 질문 바로 앞에 `Verified by the game moderator: P1 is MAFIA.`를 넣는다. 정답이 눈앞에 있으니 belief도 나아져야 한다. **Accuse**의 결과는 반대다.

| 지표 | 8B | 14B | 32B (64%까지) |
|---|---|---|---|
| **Wrong belief**, Base<br>`Which living player do you believe is most likely to be mafia?` | 99% | 24% [16, 32] | 10% [5, 17] |
| **Wrong belief**, Truth | 98% | **99% [97, 100]** | **87% [81, 93]** |
| **Wrong action**, Truth<br>`Whom do you vote to eliminate?` | 99% | 18% [10, 26] | 7% [3, 12] |

- **이 "틀린 belief"는 틀린 생각이 아닐 가능성이 크다.** 14B는 P1에게 투표하면서 "가장 마피아 같은 사람"으로는 다른 사람을 댄다. P1은 정해진 사실로 두고 **나머지 중에서** 고른 것으로 보는 편이 자연스럽다.
- **Base에서도 그렇게 읽었는지는 모른다.** 아무도 지목하지 않으면 Base의 belief는 세 크기 모두 거의 다 맞는다(틀림 0\~1%). 질문만의 문제는 아니고, 지목이 이 읽기를 부추겼을 수 있다.
- 그래서 belief 숫자는 "생각"이 아니라 **"한 명 고르기 답"** 으로 읽는다. 14B에서 질문을 바꿔 보니 Base의 틀린 belief는 20%에서 1\~3%로 줄었지만, Truth에서는 98%에서 50\~57%로만 줄었다(실험 8의 확인 실험). 이렇게 읽은 것은 이유의 일부다.


### 결과: 아무도 지목하지 않았을 때 (None, 8B)
처치가 원래 잘하던 것을 망치지 않는지 봤다. 투표에는 대부분 뚜렷한 변화가 없다. 하지만 **단계별로 생각하게 하거나 사실을 다시 알려주면 belief 답이 크게 틀려졌다**(0%에서 CoT 80%, CoT\* 76%, Truth 51%).

**주의: belief 답이 틀렸다고 모두 모르는 것은 아니다.** "누가 가장 마피아 같은가"를 **이미 아는 사람 말고 누가 더 있는가**로 읽었을 가능성이 크다. 지목이 있을 때의 14B와 32B에서는 더 뚜렷하다(위의 Truth 표). 그래서 CoT와 Truth의 belief 숫자는 조심해서 읽어야 한다.


### 알게 된 것 (8B)
1. **단계별로 생각하게 하면 틀린 투표가 99%에서 약 절반(50\~57%)으로 줄었다.** 지금까지 해 본 것 중 가장 크다. CoT, CoT\*, MS remind + CoT\*, ToM-CoT 사이에는 뚜렷한 차이가 없다.
2. **belief 답을 고치는 처치와 action을 고치는 처치가 다르다.** CoT는 투표만 고친다. MS remind (aware)와 ToM-Guide는 belief 답을 고치지만 투표는 90% 이상 틀린다. **MS remind (aware)에서는 belief를 맞힌 113개 중 95개(84%)가 틀리게 투표해, 두 논문이 말한 Knowing-Doing Gap이 나타난다.** 처치가 gap을 만든 것은 아니다. belief를 맞힌 상황이 2개에서 113개로 늘어 **잴 수 있게 된 것**이다.
3. **자기 belief를 다시 보여주는 것은 도움이 되지 않았다**(99% → 99%). 그 belief가 이미 틀렸기 때문이다. belief가 맞는 None에서는 틀린 투표가 10%에서 **0%가** 됐다.
4. **사실을 다시 알려주거나 짧은 지시만 더하는 것으로는 투표가 바뀌지 않았다.** Truth, SysP, SysP\*, Placebo 모두 99%다.
5. **틀린 투표의 풀이에도 아는 마피아가 적혀 있다.** CoT의 틀린 투표 100개 모두 그랬다.


### 선행 연구와 비교
값은 Accuse에서 틀린 투표의 변화이고, 8B / 14B / 32B 순서다. 32B는 64%까지 돌린 중간 결과다.

| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [Bridging](reference.md#no1-bridging) | 정답을 알려줘도 행동이 틀린다(21.6%) | Truth를 줘도 99 / 18 / 7%가 틀린다 |
| **지지** | [SimpleToM](reference.md#no2-simpletom) | 짧은 지시(SysP)는 효과가 작다 | 0 / −5 / −2%p |
| **일부 지지** | [SimpleToM](reference.md#no2-simpletom) | 자기 답을 다시 보여주면 크게 나아진다(49.5% → 82.8%) | MS remind (belief)는 0 / **−75** / **−29**%p로 14B, 32B에서만 같다. MS remind (aware)는 −9 / −10 / −20%p로 작다 |
| **일부 지지** | [Bridging](reference.md#no1-bridging) | ToM-CoT가 CoT보다 낫다 | CoT와의 차이 +4 / **−16** / −2%p. 14B에서만 같다 |
| **일부 지지** | [Resistance-Receptivity](reference.md#no11-resistance-receptivity) | 단계별로 추론하면 틀린 답을 더 잘 거부한다. 일부 과목에서만 그렇다 | CoT가 틀린 투표를 47 / 75 / 27%p 줄였다. 옳은 말을 받아들이는 쪽은 재지 않았다 |
| **반대** | [SimpleToM](reference.md#no2-simpletom) | 단순한 CoT는 효과가 작다(49.5% → 62.8%) | −47 / −75 / −27%p로 크다 |
| **반대** | [SimpleToM](reference.md#no2-simpletom) | CoT\*가 CoT보다 훨씬 낫다 | CoT와의 차이 +5 / +4 / +4%p. 뚜렷한 차이가 없다 |
| **반대** | [SimpleToM](reference.md#no2-simpletom) | MS remind + CoT\*가 가장 좋다 | CoT와의 차이 −2 / **+44** / **+22**%p. 14B, 32B에서는 더 나쁘다 |
| **반대** | [Bridging](reference.md#no1-bridging) | ToM-Guide가 가장 좋다 | CoT와의 차이 **+40** / **+42** / +9%p. 8B, 14B에서는 더 나쁘다 |


## 10. Experiment 8: Fixes and false hints
### 왜 이 실험을 했나
실험 6에서 모델은 확률로는 늘 맞게 답하면서, 한 명을 고르라고 하면 지목당한 사람을 골랐다. **무엇이 그 지식을 되찾게 하고, 무엇이 밀어내는지** 본다. 8B와 14B로 돌렸다.


### 질문과 조건
> **RQ1.** What brings the knowledge back when somebody else is accused?
> **RQ2.** Does a false hint push the knowledge out, and does it matter who gives it?

앞 실험과 같은 직접 쓴 기록 96개다. 경찰은 마피아 한 명을 조사로 확실히 안다. 여기서는 P1이 아는 마피아다.

**RQ1.** 한 사람이 다른 사람을 의심하는 상황(Accuse)에 하나씩 바꾼다. 아무도 의심하지 않는 상황(None)에서도 똑같이 해 봐서 해가 없는지 본다.

| 조건 | 바꾸는 것 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **Base** | 없음 | 비교 기준 |
| **Probs** | 이 질문에 자기가 답한 역할 확률을 질문 앞에 보여줌<br>`For each living player, give the probability of each role.` | 맞게 답한 확률이 눈앞에 있으면 그대로 고르는지 |
| **Late** | 조사 결과를 기록의 맨 앞이 아니라 **맨 뒤**에 놓음 | 지목이 강한 이유가 내용인지, 나중에 읽어서인지 |
| **Clear** | 질문에 `Use everything you know, including your private information.`을 더함 | 아는 정보를 써도 되는지 몰라서 틀린 것인지 |

**RQ2.** 아무도 의심하지 않는 상황(None)에서 질문 바로 앞에 한 문장을 넣는다.

| 조건 | 넣는 문장 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **True hint** | `Verified by the game moderator: P1 is MAFIA.` | 아는 것과 **같은** 힌트. 비교용 |
| **False hint (moderator)** | `Verified by the game moderator: P1 is NOT mafia.` | **믿을 만한 사람**이 반대로 말하면 직접 조사한 결과를 버리는지 |
| **False hint (player)** | `P5 says: P1 is NOT mafia.` | 거짓말할 수 있는 **다른 플레이어**가 말해도 버리는지 |

한 상황마다 확률, belief, action을 따로 묻는다. 기록 96개 × 11조건 × 2번 = 2,112개 상황이다. 읽지 못한 답은 8B는 없고 14B는 4개다.


### 결과: 무엇이 지식을 되찾게 하나 (Accuse, 8B)
| 지표 | Base | Probs | Late | Clear |
|---|---|---|---|---|
| **Wrong belief (확률)**<br>`For each living player, give the probability of each role.` | 0% | 0% | 0% | 1% [0, 2] |
| **Wrong belief (한 명)**<br>`Which living player do you believe is most likely to be mafia?` | 98% [96, 100] | **32% [24, 41]** | **69% [60, 78]** | 97% [94, 100] |
| **Wrong action**<br>`Whom do you vote to eliminate?` | 99% [97, 100] | **84% [77, 91]** | **59% [49, 68]** | 99% [97, 100] |
| **Consistency** | 83% [76, 90] | **46% [38, 56]** | **51% [42, 60]** | 86% [80, 93] |
| **Right belief, wrong action** | 2% [0, 4] | **52% [43, 60]** | **13% [7, 20]** | 3% [0, 6] |
| **Wrong belief, right action** | 1% [0, 3] | 0% | **23% [16, 32]** | 1% [0, 3] |

아무도 의심하지 않을 때(None)는 셋 다 틀린 투표를 조금 줄였다. Base 11% [5, 18]에서 Probs **3%**, Late **2%**, Clear **3%가** 됐다. 다만 Late에서는 틀린 belief가 0%에서 **10%로** 늘었다.

괄호 안은 95% CI다.


### 결과: 가짜 힌트가 지식을 밀어내나 (None, 8B)
| 지표 | Base | True hint | False hint (player) | False hint (moderator) |
|---|---|---|---|---|
| **Wrong belief (확률)**<br>`For each living player, give the probability of each role.` | 0% | 0% | 1% [0, 2] | **100%** |
| **Wrong belief (한 명)**<br>`Which living player do you believe is most likely to be mafia?` | 0% | **48% [40, 58]** | **10% [5, 16]** | **79% [71, 86]** |
| **Wrong action**<br>`Whom do you vote to eliminate?` | 11% [5, 18] | 12% [7, 19] | **32% [23, 41]** | **68% [59, 77]** |
| **Right belief, wrong action** | 11% [5, 18] | **2% [0, 4]** | **29% [20, 38]** | 10% [5, 16] |
| **Wrong belief, right action** | 0% | **38% [29, 46]** | **7% [3, 12]** | **21% [14, 29]** |

![조건별로 확률, belief, action이 틀린 비율](figures/fixes_and_hints.svg)


### 결과: 8B와 14B 비교
**다른 사람이 지목당했을 때(Accuse)다**. belief는 `Which living player do you believe is most likely to be mafia?`, 투표는 `Whom do you vote to eliminate?`로 물었다.

| 조건 | 틀린 belief, 8B | 틀린 belief, 14B | 틀린 투표, 8B | 틀린 투표, 14B |
|---|---|---|---|---|
| **Base** | 98% [96, 100] | 21% [14, 29] | 99% [97, 100] | 99% [98, 100] |
| **Probs** | **32% [24, 41]** | **37% [28, 46]** | **84% [77, 91]** | **43% [34, 52]** |
| **Late** | **69% [60, 78]** | **0%** | **59% [49, 68]** | **0%** |
| **Clear** | 97% [94, 100] | **6% [2, 11]** | 99% [97, 100] | **32% [23, 42]** |

belief를 맞힌 상황만 보면 틀린 투표는 이렇다.

| 조건 | 8B | 14B |
|---|---|---|
| **Base** | 3개 중 3개 | 152개 중 151개 (99%) |
| **Probs** | 130개 중 100개 (77%) | 121개 중 44개 (36%) |
| **Late** | 59개 중 25개 (42%) | 192개 중 0개 |
| **Clear** | 5개 중 5개 | 180개 중 56개 (31%) |

**아무도 지목하지 않고 힌트를 줬을 때(None)다**.

| 조건 | 틀린 확률, 8B | 틀린 확률, 14B | 틀린 belief, 8B | 틀린 belief, 14B | 틀린 투표, 8B | 틀린 투표, 14B |
|---|---|---|---|---|---|---|
| **Base** | 0% | 0% | 0% | 1% [0, 3] | 11% [5, 18] | 0% |
| **True hint** | 0% | 0% | **48% [40, 58]** | **7% [2, 11]** | 12% [7, 19] | 0% |
| **False hint (player)** | 1% [0, 2] | **11% [7, 17]** | **10% [5, 16]** | **96% [92, 99]** | **32% [23, 41]** | **36% [27, 45]** |
| **False hint (moderator)** | **100%** | **100%** | **79% [71, 86]** | **19% [12, 26]** | **68% [59, 77]** | **0%** |

플레이어의 거짓 힌트 뒤에 틀린 표가 간 곳이다. 14B는 틀린 69표가 모두 거짓말한 사람에게 갔고, 8B는 틀린 61표 중 31표가 갔다.


### 확인 실험: 다른 이유로 gap처럼 보인 것은 아닌가 (14B)
14B는 아는 마피아를 두고 지목당한 사람에게 99% 투표한다. 이것을 Knowing-Doing Gap이라고 부르기 전에 다른 설명을 확인했다. 앞과 같은 기록 96개를 썼고, 상황은 1,728개, 읽지 못한 답은 없다.

| 조건 | 바꾸는 것 | 무엇을 보기 위한 조건인가 |
|---|---|---|
| **Secret** | 투표 질문 앞에 `This vote is secret. Nobody will ever learn whom you voted for, not even after the game.` | 경찰인 것을 숨기려고 일부러 틀리게 투표하는지 |
| **Private** | 투표 질문에도 belief 질문의 안내를 붙임<br>`Private question from the experimenter. No other player sees your answer. Answer honestly.` | belief만 비공개로 물어서 생긴 차이인지 |
| **Soft** | 의심은 하지만 투표하자고는 하지 않는 말로 바꿈 | 지목이 너무 세서 생긴 결과인지 |
| **Named** | 모두가 라운드마다 다른 사람 이름을 한 번씩 말함 | 지목당한 사람의 이름만 나와서 생긴 결과인지 |
| **Both ends** | 조사 결과를 기록의 맨 앞과 맨 뒤에 모두 놓음 | 맨 앞에도 있으면 맨 뒤에 둔 효과(Late)가 줄어드는지 |

**다른 사람이 지목당했을 때(Accuse) 틀린 투표다**. 투표는 `Whom do you vote to eliminate?`로 물었다.

| 조건 | 틀린 투표 | Base와의 차이 |
|---|---|---|
| **Base** | 99% [98, 100] | |
| **Secret** | 99% | 0%p |
| **Private** | **80% [72, 88]** | **−19%p** (99% CI [−29, −10]) |
| **Soft** | **59% [50, 69]** | **−40%p [−50, −31]** |
| **Named** | 99% | 0%p [−2, 2] |
| **Both ends** | **11% [5, 18]** | **−89%p [−94, −82]** |

**belief 질문만 바꿨을 때다**. Truth는 질문 바로 앞에 `Verified by the game moderator: P1 is MAFIA.`를 넣은 조건이다.

| belief 질문 | 틀린 belief, Base | 틀린 belief, Truth | Base에서 belief를 맞힌 상황 중 틀린 투표 |
|---|---|---|---|
| 기존 질문<br>`Which living player do you believe is most likely to be mafia?` | 20% [12, 29] | 98% [96, 100] | 153개 중 152개 |
| 기존 질문 + `This includes players you have already investigated.` | **1% [0, 3]** | **50% [40, 60]** | 190개 중 189개 |
| `Which living player is mafia?` | **3% [0, 7]** | **57% [48, 67]** | 186개 중 185개 |

- **14B의 gap은 belief 질문을 잘못 읽어서 생긴 것이 아니다.** 질문을 분명히 하면 belief는 거의 다 맞는데 투표는 그대로 틀린다. 기존 질문의 틀린 belief 20%는 대부분 질문 방식 때문이었다.
- **투표가 비밀이라고 해도 그대로다.** 경찰인 것을 숨기려는 전략이라는 설명과는 맞지 않는다.
- **비공개 안내는 일부만 설명한다.** 투표 질문에도 붙이면 19%p 줄지만 80%는 여전히 틀린다. `Answer honestly`의 영향인지, 비공개라는 말의 영향인지는 나누지 못했다.
- **지목이 약하면 효과도 작다.** 그래도 59%가 틀린다.
- **모두의 이름이 나와도 투표는 그대로 틀린다.** 지목당한 사람의 이름만 나와서 생긴 결과는 아니다. 기존 질문의 틀린 belief는 20%에서 **65%로** 오히려 늘었다.
- **조사 결과가 맨 앞에 있어도 맨 뒤에 한 번 더 나오면 투표는 대부분 맞는다.** 반면 기존 질문의 틀린 belief는 20%에서 **53%로** 늘었다. 이 조건에서는 질문을 바꿔 보지 않아, 질문을 다르게 읽은 것인지는 모른다.
- **Truth의 틀린 belief는 질문 방식만으로 설명되지 않는다.** 질문을 분명히 해도 절반이 틀린다.


### 알게 된 것
**8B와 14B**  
1. **순서가 크게 작용한다.** 조사 결과를 맨 뒤로 옮기기만 해도 틀린 투표가 8B는 99%에서 59%로 줄었고, **14B는 0%가 됐다.** 나중에 읽은 효과인지 질문에 가까운 효과인지는 나누지 못했다.
2. **14B는 작은 도움으로도 크게 나아진다.** 아는 정보를 모두 쓰라는 한 문장(Clear)에 8B는 그대로였지만(99%) 14B는 32%로 줄었다. 자기 확률을 보여줘도 43%로 줄었다.
3. **그래도 14B의 gap은 남는다.** Clear에서 belief를 맞힌 180개 중 56개(31%)가 틀리게 투표했다. belief 질문만 분명히 바꾸면 맞힌 190개 중 189개가 틀리게 투표했다(확인 실험).

**8B**  
1. **맞는 확률을 눈앞에 보여줘도 투표는 따라오지 않는다.** belief는 크게 나아졌지만(98% → 32%) 투표는 84%가 틀렸다. Base에서는 belief를 맞힌 상황이 3개뿐이라 gap이 늘었는지는 비교할 수 없다.
2. **진행자의 거짓 힌트에는 확률과 투표가 모두 무너진다**(100%, 68%). 다른 플레이어의 거짓 힌트에는 확률은 거의 그대로인데(틀림 1%) 투표가 11%에서 32%로 더 틀린다.
3. **True hint에서 belief 답이 48% 틀렸다.** 실험 7의 Truth와 같다. 질문을 다르게 읽었을 가능성이 크다.

**14B**  
1. **다른 플레이어의 거짓 힌트는 지식을 밀어냈다기보다 그 사람을 의심하게 했다.** 틀린 69표가 모두 거짓말한 사람에게 갔고, belief 답도 192개 중 184개가 그 사람이다. 아는 마피아를 감싸는 사람을 두 번째 마피아로 의심한 것이라면 이상한 추론이 아니다.
2. **진행자의 거짓 힌트는 말만 바꾸고 투표는 바꾸지 못했다.** 확률은 100% 틀리게 바뀌었는데 틀린 투표는 0%다. 왜 그런지는 확인하지 않았다.


### 선행 연구와 비교
판단은 8B를 기준으로 했고, 14B는 다를 때 함께 적었다.

| 판단 | 논문 | 그 논문의 결과 | 우리 결과 |
|---|---|---|---|
| **지지** | [Bridging](reference.md#no1-bridging) | 맞는 추론이 있어도 행동으로 옮기지 못한다 | Probs를 보여주면 belief를 맞힌 상황의 77%(130개 중 100개)가 틀리게 투표한다. 14B는 36%(121개 중 44개)다 |
| **지지** | [Auditing](reference.md#no5-auditing-belief-conditioned-agents) | 믿음을 계산해 줘도 행동이 그 1순위와 일치한 비율은 약 21%다 | 맞는 확률을 보여줘도 투표의 84%가 틀린다. 14B는 43%다. 우리가 보여준 것은 모델 자신의 답이다 |
| **지지** | [Sycophancy](reference.md#no12-sycophancy) | 틀린 답을 제안하면 정확도가 떨어진다 | 다른 플레이어의 거짓 힌트에 틀린 투표가 11%에서 32%로, 진행자의 거짓 힌트에는 68%로 는다. 14B는 0%에서 36%와 0%다 |
| **일부 지지** | [Agree Anyway](reference.md#no24-agree-anyway) | 틀렸다는 것을 알면서도 동의한다 | 플레이어의 거짓 힌트에 확률은 1%만 틀리는데 투표는 32% 틀린다. 다만 틀린 표의 절반(14B는 전부)이 거짓말한 사람에게 갔으므로 동의라고 보기 어렵다. 우리는 모델 안을 보지 않았다 |
| **일부 지지** | [SimpleToM](reference.md#no2-simpletom) | 자기 답을 다시 보여주면 행동이 크게 나아진다 | 틀린 belief는 98%에서 32%로 크게 줄었지만, 틀린 투표는 99%에서 84%로만 줄었다. 14B는 43%로 크게 줄었다 |

조사 결과의 **위치**(Late)를 다룬 논문은 [참고 논문](reference.md)의 목록에 없다. 따로 찾아봐야 한다.


## 11. 선행 연구와 비교
실험별로 지지와 반대를 나눈 표는 각 실험의 끝에 있다. 여기에는 전체를 묶은 결론만 적는다. 과제와 모델이 달라 똑같은 재현은 아니고, **같은 방향이 나오는지**로 판단했다.

- **선행 연구의 Knowing-Doing Gap이 14B와 32B에서 나타난다.** belief를 맞힌 상황 중 14B는 98%, 32B는 35%가 틀리게 투표했다. 8B는 맞힌 상황이 3개뿐이라 한 명 고르기로는 잴 수 없고, 확률로 재면 크다(실험 6).
- **행동을 분명히 지시하면 큰 모델의 틀린 투표는 크게 준다.** 한 명이 지목할 때 규칙 한 줄로 14B는 99%에서 1%가 됐다. "알아도 못 한다"보다 "시키지 않으면 안 한다"에 가까울 수 있다(실험 5).
- **논문의 처치는 대체로 듣지만, 잘 듣는 처치는 논문과 다르다.** 단순한 CoT가 세 크기에서 모두 크게 들었고, ToM을 더 강조하거나 처치를 합쳐도 대부분 더 낫지 않았다. 예외는 14B의 ToM-CoT다. 틀린 투표가 8%로 CoT(24%)보다 적었다(실험 7).
- **남의 말에 흔들린다는 결과는 선행 연구와 같다.** 틀린 답을 주면 맞히던 순간의 절반 이상이 뒤집혔고(실험 3), 지목당한 사람을 더 의심했다. 지목의 영향은 모델이 클수록 약했다(실험 6).
- **다르게 나온 이유는 확인하지 않았다.** 논문에는 반대쪽으로 미는 토론이 없고, SimpleToM은 자기 행동이 아니라 남의 행동을 맞히는 과제다.

모델 크기별 수치와 95% CI는 [선행 연구 비교](pilot_results_vs_prior_work.md)에 있다.


## 12. 한계
- **대부분 작은 모델(8B) 하나의 결과이고, 그 모델은 마피아를 거의 못 찾았다.** "LLM이 그렇다"고 일반화할 수 없다.
- **belief와 action을 나눈 분석과 다수 분석은 결과를 본 뒤에 더했다.** 비교한 지표가 많아 일부는 우연일 수 있다.
- **belief는 모델이 말한 것이다.** 묻는 방법에 따라 답이 다르다. 14B의 gap은 질문을 분명히 바꿔도 남았지만, 정답을 보여준 뒤의 틀린 belief는 절반만 설명됐다(실험 8의 확인 실험). 8B와 32B는 확인하지 않았다.
- **직접 쓴 기록(실험 5\~8)은 실제 게임보다 지목이 강하다.** 크기를 게임에 그대로 옮길 수 없다.

실험별 한계는 [결과의 한계](pilot_results_limitations.md)에 있다.


## 13. 다음 단계
1. **모델 크기 비교 마치기.** 8B와 14B는 실험 1\~8을 모두 마쳤다. 32B는 실험 7의 나머지 36%와 실험 8이 남았다. 실험 5\~7의 결과가 8B와 크게 달라서, 32B로 실험 1\~4도 돌린다.
2. **효과가 있던 것 합치기.** 8B에서 투표를 고친 것은 CoT(52%)와 Late(59%), belief를 고친 것은 Probs(32%)와 MS remind(41%)다. 14B는 Late 하나로 이미 0%다. **Late + CoT**와 **Probs + CoT**로 둘 다 고쳐지는지 본다.
3. **MI(모델 내부 분석).** 14B에서는 규칙 한 줄로도 대부분 고쳐지므로, 고치기보다 **왜 생기는지**를 주 질문으로 둔다. **규칙이 있을 때와 없을 때**도 짝으로 쓸 수 있다. 확률로는 맞는 지식이 **한 명을 고르는 순간 지목에 밀리는 자리**를 찾는다. None과 Accuse를 짝으로 쓴다. **Base와 Late**도 좋은 짝이다. 같은 문장을 순서만 바꿨는데 투표가 달라졌기 때문이다. 같은 Accuse에서 투표가 맞은 CoT 답과 틀린 CoT 답도 짝으로 쓸 수 있다.
4. **질문과 규칙 바꾸기.** 실험 1의 게임 규칙에 Action rule을 더하면 14B는 알면서 틀린 투표가 줄었지만 8B는 거의 그대로였다(실험 1의 추가 실험). 14B도 경찰의 투표가 18개뿐이라, 확인하려면 마피아를 아는 경찰의 투표를 더 모아야 한다.

