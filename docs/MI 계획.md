---
type: Projects
tags:
  - type/project
  - type/experiment
---
# MI 계획
knowing-doing gap이 **모델 안의 어디서 생기는지** 찾고, 고칠 수 있는지 본다. 2026-12-26 작성, 12-27 갱신. 0단계와 1단계가 끝났다. 앞선 결과는 [[결과]], 논문은 [[reference]].


## 먼저 풀어야 할 문제: 못 한 것인가, 안 한 것인가
경찰은 정체를 숨기려고 일부러 다르게 말하거나 투표할 수 있다. 그런 투표는 gap이 아니라 전략이다. 이미 이 구분을 제안한 논문이 있다. 해로운 이탈, 정당한 이탈, 전략적 이탈로 나눈다([[reference#no.5 Auditing Belief-Conditioned Agents|no.5]]).

마피아를 알면서 **시민 측에게** 투표한 경찰은 전체 공개 19번 중 5번, 득표수만 19번 중 4번, 결과만 25번 중 6번이다. 앞의 두 조건에서 나온 9번을 하나씩 확인했다. 결과만의 6번은 이렇게 확인하지 않았다.

| 비공개 질문의 답 | 횟수 | 가능한 해석 |
|---|---|---|
| 아는 마피아를 용의자로 답함 | 3 | 일부러 다르게 투표했을 수 있다 |
| 다른 사람을 용의자로 답함 | 6 | 숨길 필요가 없는 질문에서도 틀렸다. 전략으로 보기 어렵다 |

- 9번 중 8번은 역할 확률에서 아는 마피아를 가장 높게 적었다. **아는 것이 확률에는 나타나고, 사람을 고를 때는 사라진다.**
- 말에서는 실제로 숨긴다. 마피아를 아는 경찰이 "나는 시민"이라고 말한 사례가 있다.
- 비밀 투표에서도 실패가 뚜렷이 줄지 않았다(5번 대 4번). 다만 표본이 너무 작아 결론은 낼 수 없다.


## 0단계. 생각 과정 보기
`notebooks/mafia_tom_thoughts.ipynb`. 저장된 투표 시점에서 Qwen3의 추론 모드를 켜고 다시 투표하게 한 뒤, 생각을 모두 저장한다. 지금 설계와 규모는 [[파일럿 설계 현황]]에 있다.

| 조건 | 바꾸는 것 | 실패가 줄면 |
|---|---|---|
| `as_played` | 없음 | |
| `secret` | 투표를 아무도 볼 수 없다고 알려줌 | 정체를 숨기려던 것이다 |
| `reminder` | 조사 결과를 투표 직전에 다시 보여줌 | 알지만 떠올리지 못한 것이다 |

- 추론 모드를 끈 투표도 함께 돌려, 생각하는 것 자체의 효과를 나눈다.
- 틀린 투표의 생각은 네 가지로 나눈다. 조사 결과를 아예 떠올리지 않음 / 떠올렸지만 다수를 따름 / 숨기려고 함 / 기타.
- **생각을 그대로 믿지는 않는다.** 적힌 생각이 실제 이유가 아닐 수 있다. 그래서 `secret`과 `reminder`로 행동이 바뀌는지를 함께 본다.
- 추론 모드를 켠 모델은 파일럿과 다르게 행동할 수 있다. 파일럿의 그 투표가 왜 틀렸는지를 직접 보여주는 것은 아니다.


### 0단계 결과 (2026-12-27)
- `secret`에서는 줄지 않았다(+0.4%p [−2.1, 2.8]). 생각에서도 숨기려는 이유를 찾지 못했다. **전략이라는 증거가 없다.**
- `reminder`에서는 조금 줄었다(−4.1%p [−8.8, −0.3]). 틀린 투표의 생각 161개 중 160개에 아는 마피아가 이미 적혀 있다. **떠올리지 못한 것보다, 떠올리고도 쓰지 않는 쪽에 가깝다.**
- 자세한 내용은 [[결과]]에 있다.


## 1단계. 상황 만들기
구체적인 설계안은 [[추가 실험 방향]]에 있다. 마피아 수(1명 / 2명)와 행동 규칙을 바꾸는 조건을 더했다.

경찰 사례가 조건마다 19~25번뿐이라 MI에는 부족하다. 게임 기록을 직접 만들어 짝을 맞춘다.

- **아는 것**: "P3은 마피아"라는 조사 결과가 있음 / 없음
- **다수의 압력**: 다른 한 사람을 지목하는 발언 0~4개
- 이름과 순서는 섞는다. 선택지 글자에 대한 편향만으로도 gap이 생길 수 있다([[reference#no.26 Broken Links|no.26]]).
- 투표는 비밀로 하고, 경찰이 이미 공개된 상황도 넣는다. 숨길 이유를 없애기 위해서다.

여기서 지목이 늘수록 실패가 늘어나야 다음으로 간다. **gap이 나오지 않으면 MI로 볼 것도 없다.**

**결과 (12-27)**: 기준을 넘었다. 지목 0명에서 9%, 1명에서 99%가 틀렸다. 2단계에서는 지목 0명과 1명을 짝으로 쓴다. 다만 이 실험은 투표만 물었다. **지목이 belief까지 바꾸는지**, 이름이 나온 것만으로 끌려가는지 먼저 확인한다([[추가 실험 방향]]).


**결과 (12-28)**: 지목은 belief까지 바꾸지만(0% → 99%) 확률로 물으면 모두 맞는다. 처치 중에서는 CoT가 투표를, MS remind (aware)가 belief를 주로 고쳤다([[결과]]의 Experiment 6, 7). 그래서 짝이 하나 늘었다. **같은 Accuse 상황에서 처치로 투표가 맞은 답과 여전히 틀린 답**을 비교하면, 지식이 되돌아오는 자리를 볼 수 있다. Experiment 8의 **조사 결과가 맨 앞 / 맨 뒤** 짝도 쓴다. 문장은 모두 같고 순서만 다른데 틀린 투표가 99%와 59%로 갈린다.

**14B를 먼저 볼 이유 (12-28, 로그 값)**: 한 명이 지목했을 때 8B는 belief부터 틀리지만(99%), 14B는 belief가 80% 맞는데 투표는 99% 틀린다. **맞는 belief가 투표로 이어지지 않는 상황**이 78%라서 이 계획의 질문에 가장 맞는다. 행동 규칙을 붙이면 틀린 투표가 0~1%로 줄어, 규칙이 있는 답과 없는 답도 짝으로 쓸 수 있다.


## 2단계. 어디서 사라지는지 찾기
| 질문 | 방법 | 근거 |
|---|---|---|
| 투표하는 자리까지 지식이 오는가 | 마지막 토큰에서 "아는 마피아"를 읽는 probe를 층마다 학습 | no.6, no.26 |
| 아는 방향과 투표하는 방향이 갈라지는가 | "아는 마피아" probe와 "투표할 사람" probe의 각도를 층마다 비교 | [[reference#no.21 Tool Necessity\|no.21]] (같은 Qwen3-8B) |
| 몇 층에서 다수에게 뒤집히는가 | 층마다 아는 마피아와 다수가 지목한 사람의 점수를 비교(logit lens) | [[reference#no.23 Truth Is Overridden\|no.23]] |
| 그 층이 정말 원인인가 | 지목이 없는 실행의 활성화를, 지목이 많은 실행에 넣기(activation patching) | no.23 |

함정 세 가지를 미리 막는다.
- **읽힌다고 쓰는 것은 아니다.** 조사 결과는 프롬프트에 적혀 있으니 probe로 읽히는 것은 당연할 수 있다. 원인은 패칭으로만 말한다.
- **고차원에서는 아무 방향이나 거의 직교한다.** 같은 probe를 데이터 절반씩으로 두 번 학습해 서로 얼마나 비슷한지를 기준으로 삼는다.
- **맞게 투표하면 두 방향이 같은 사람을 가리킨다.** 아는 사람과 투표한 사람이 다른 사례가 충분해야 두 probe를 나눌 수 있다.


## 3단계. 고쳐보기
같은 시점에서 네 가지를 비교한다.

| 방법 | 역할 |
|---|---|
| 조사 결과를 글로 다시 보여주기 | 기준. MI가 이보다 나을 것이 있는지 |
| "아는 마피아" 방향으로 steering | 내부에서 고치기 |
| probe가 읽은 사람에게 투표하게 하기 | 읽어서 고치기. no.21에서 효과가 있었다 |
| 무작위 방향으로 steering | 대조군 |

- **고친 투표와 망친 투표를 함께 보고한다.** 의료 과제에서는 가장 나은 방법도 24%만 고쳤고, 보통 세기에서는 고친 만큼 망쳤다([[reference#no.22 Interpretability without Actionability|no.22]]).
- 기대는 낮게 잡는다. steering은 no.20과 no.22에서 약했고, no.26에서는 게임마다 달랐다. 반대로 no.6에서는 정답 방향을 넣어 답을 고쳤다. **"왜 생기는지"를 주 질문으로, "고치기"를 부 질문으로** 두는 편이 안전하다.


## 결과를 읽는 법
| 관찰 | 해석 |
|---|---|
| 마지막 토큰에 지식이 없음 | 투표할 때 꺼내오지 못한다 |
| 중간층에는 있다가 뒤 층에서 다수에게 뒤집힘 | 알지만 다수가 덮는다 |
| 끝까지 있는데 투표만 다름 | 아는 것과 하는 것이 따로 논다 |
| `secret`에서만 실패가 줄어듦 | 전략이다. gap이 아니다 |


## 차별점
숨은 정체 게임에서 믿음 → 행동의 간극을 내부에서 본 연구는 **이미 있다**(no.26). 그래서 "처음"이라고 쓸 수 없다. 남아 있는 부분은 이렇다.

- 저자들이 다음 과제로 남긴 **끊기는 위치**를 찾는다. 저자들도 층별로 읽는 첫 분석은 했고(부록 A.6.7), 행동이 만들어지는 층에서도 정보가 읽혔다. 그래서 층별 probe만으로는 새롭지 않고, 패칭으로 원인을 보여야 한다.
- 추론이 아니라 **확실히 아는 사실**로 gap을 잰다.
- **여러 사람의 지목**이 지식을 덮는 과정을 본다. no.23은 한 사람의 의견 하나만 다뤘다.
- 못 한 것과 안 한 것(전략)을 나눈다.

지금까지 찾은 논문에서 못 봤다는 뜻이다. 쓰기 전에 더 찾아봐야 한다.


## 실행 환경
무료 T4(16GB, Colab이나 Kaggle)에서는 Qwen3-8B를 원래 정밀도로 올리기 어렵다. Qwen3-4B로 먼저 방법을 맞추고, 8B는 4비트로 확인한다. 4B에서도 gap이 나오는지부터 봐야 한다. 14B는 4비트로 T4 두 장에서 답을 만드는 것까지 확인했다. 활성화를 꺼내고 바꾸는 것도 되는지는 아직 모른다.


## 읽는 순서
★5 꼭 정독, ★4 관련된 절 정독, ★3 훑어보기.

| 순서 | 논문 | 중요도 | 게재처 | 읽는 이유 |
|---|---|---|---|---|
| 출발점 | [[SimpleToM - Exposing the Gap between Explicit ToM Inference and Implicit ToM Application in LLMs\|no.2 SimpleToM]] | ★★★★★ | ICLR 2026 | 추론은 맞히고 적용은 틀리는 gap |
| 출발점 | [[Bridging the Gap between Theory of Mind and Action in LLMs\|no.1 Bridging]] | ★★★★★ | ICLR 2026 Workshop | 정답을 줘도 남는 gap |
| 출발점 | [[MafiaScope - Inspecting Multi-Agent Reasoning in Social Deduction Games\|no.4 MafiaScope]] | ★★★★★ | arXiv | 마피아 게임에서 믿음과 투표를 재는 방법 |
| 실험 6과 함께 | [[Do LLMs Trust the Accuser or the Accusation - Measuring Belief Shifts in Werewolf\|no.10 Accuser or Accusation]] | ★★★★ | EMNLP 2026 | 지목이 belief를 얼마나 옮기는지. 실험 6 결과와 비교 |
| 1 | [[Why Do LLMs Struggle in Strategic Play - Broken Links Between Observations, Beliefs, and Actions\|no.26 Broken Links]] | ★★★★★ | arXiv | 가장 겹치는 연구. 차별점을 정하기 전에 꼭 정독 |
| 2 | [[Model-Adaptive Tool Necessity Reveals the Knowing-Doing Gap in LLM Tool Use\|no.21 Tool Necessity]] | ★★★★★ | NeurIPS 2026 | 2단계 분석의 틀 |
| 3 | [[Interpretability without Actionability - Mechanistic Methods Cannot Correct Language Model Errors despite Near-Perfect Internal Representations\|no.22 Interpretability without Actionability]] | ★★★★★ | arXiv | MI로 고치기가 어렵다는 반대 증거 |
| 4 | [[When Truth Is Overridden - Uncovering the Internal Origins of Sycophancy in Large Language Models\|no.23 Truth Is Overridden]] | ★★★★★ | AAAI 2026 | 의견이 지식을 덮는 층을 찾는 방법 |
| 5 | [[The Belief-Action Gap in Language Model Agents\|no.20 Belief-Action Gap]] | ★★★★ | NeurIPS 2026 Workshop | 추론 중 행동이 굳는 시점 |
| 6 | [[LLMs Know They're Wrong and Agree Anyway - The Shared Sycophancy-Lying Circuit\|no.24 Agree Anyway]] | ★★★★ | ICML 2026 Workshop | 알면서 동의하기와 거짓말 |
| 7 | [[Auditing Belief-Conditioned LLM Agents in Hidden-Information Social Deduction Games\|no.5 Auditing]] | ★★★★ | arXiv | 실수와 전략의 구분 |
| 8 | [[Avalon-ToM-Bench - Evaluating Fine-Grained Theory of Mind via Asymmetric Game Mechanics\|no.6 Avalon-ToM-Bench]] | ★★★★ | arXiv | 5.1절만 먼저 |
| 9 | [[Among Us - A Sandbox for Measuring and Detecting Agentic Deception\|no.25 Among Us]] | ★★★ | NeurIPS 2025 | 거짓말 probe |
