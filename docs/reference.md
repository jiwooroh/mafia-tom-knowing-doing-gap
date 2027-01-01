---
type: Projects
tags:
  - type/project
  - type/reference
---
# reference

[[experiment_design]]의 참고 논문. 서지 정보는 2026-12-23에 arXiv와 학회 페이지에서 직접 확인했다. 정독한 것은 아니고, 읽은 범위를 논문마다 적었다.

## 한눈에 보기

중요도는 이 연구에 얼마나 직접 쓰이는지다. 논문 자체의 질이 아니다. ★5 꼭 정독, ★4 관련된 절 정독, ★3 훑어보기, ★2 필요할 때 찾아보기. 논문리딩 노트의 `priority`와 같다.

게재처는 2026-12-27에 다시 확인했다. **arXiv**는 학회나 학술지에 실렸다는 기록을 찾지 못했다는 뜻이다. **workshop**은 본학회 논문이 아니다.

| 논문 | 중요도 | 게재처 | 이 연구에서의 역할 |
|---|---|---|---|
| no.1 Bridging | ★★★★★ | ICLR 2026 **workshop** | 정답 주입, gap의 정의 |
| no.2 SimpleToM | ★★★★★ | ICLR 2026 | 추론과 적용의 분리 |
| no.3 BigToM | ★★★★ | NeurIPS 2023 Datasets and Benchmarks | 믿음과 행동의 질문 구분 |
| no.4 MafiaScope | ★★★★★ | arXiv | probe 방식, 가장 가까운 선행연구 |
| no.5 Auditing Belief-Conditioned Agents | ★★★★ | arXiv | 믿음-행동 불일치 |
| no.6 Avalon-ToM-Bench | ★★★★ | arXiv | 추론 대 행동의 반례 |
| no.7 WOLF | ★★ | NeurIPS 2025 **workshop** | 발화 단위 의심 측정 |
| no.8 Werewolf Arena | ★★★ | arXiv | 게임에 영향 없는 중간 투표 |
| no.9 Easier to Mislead | ★★★★ | Findings of EACL 2027 | 옳은 답과 틀린 답의 비대칭 |
| no.10 Accuser or Accusation | ★★★★ | EMNLP 2026 | 지목 발언이 믿음에 주는 영향 |
| no.11 Resistance-Receptivity | ★★★★ | arXiv | 틀린 답 거부와 옳은 답 수용의 맞교환 |
| no.12 Sycophancy | ★★★ | ICLR 2024 | 틀린 답 제안의 영향 |
| no.13 Cost of Consensus | ★★ | ACM CAIS (arXiv 표기) | 작은 모델끼리의 토론이 주는 손해 |
| no.14 SimToM | ★★ | ACL 2024 | 처치: 각자의 입장에서 생각 |
| no.15 ReCon | ★★★ | Findings of ACL 2024 | 처치: 사회적 추론 게임의 관점 전환 |
| no.16 Consider the Opposite | ★★ | JPSP 1984 | 사람 대상 처치: 반대로 생각하기 |
| no.17 Implementation Intentions | ★★★ | Adv. Exp. Soc. Psychol. 2006 | 사람 대상 처치: 만약-그러면 계획 |
| no.18 Perspective Mistaking | ★★ | JPSP 2018 | 사람에게는 관점 취하기가 효과 없음 |
| no.19 Knowing Others' Preferences | ★★ | JPSP 2010 | 남의 선호를 먼저 알면 결정이 나빠짐 |
| no.20 Belief-Action Gap | ★★★★ | NeurIPS 2026 **workshop** | MI: 추론 중 행동이 굳는 시점 |
| no.21 Tool Necessity | ★★★★★ | NeurIPS 2026 (arXiv 표기) | MI: 아는 방향과 하는 방향의 분리 |
| no.22 Interpretability without Actionability | ★★★★★ | arXiv | MI: 고치기가 어렵다는 반대 증거 |
| no.23 Truth Is Overridden | ★★★★★ | AAAI 2026 (저자 저장소 표기) | MI: 의견이 지식을 덮는 층 |
| no.24 Agree Anyway | ★★★★ | ICML 2026 **workshop** | MI: 알면서 동의하기와 거짓말의 공통 헤드 |
| no.25 Among Us | ★★★ | NeurIPS 2025 (arXiv 표기) | MI: 게임 속 거짓말 probe |
| no.26 Broken Links | ★★★★★ | arXiv | MI: 가장 겹치는 선행연구 |
| no.27 Confidence vs Action | ★★★★ | arXiv | 말한 확신과 행동의 불일치 |
| no.28 Say One Thing Do Another | ★★★★ | arXiv | 말한 확률과 결정이 맞는지 검사 |
| no.29 Implicit Probabilistic Reasoning | ★★ | TMLR (arXiv 표기) | 묻는 형식에 따라 답이 다름 |
| no.30 Prompt Format Sensitivity | ★★★ | ICLR 2024 | 프롬프트 형식의 영향 |

---

## ToM과 행동의 간극

### no.1 Bridging
**[[Bridging the Gap between Theory of Mind and Action in LLMs]]**
Kang, Oh, Yun. ICLR 2026 Workshop "Agents in the Wild: Safety, Security, and Beyond" 포스터. [arXiv:2612.14374](https://arxiv.org/abs/2612.14374) (2026-12-09), [학회 페이지](https://iclr.cc/virtual/2026/10016242). 방법과 결과의 주요 부분을 읽음.

- **한 줄 요약**: 네 가지 게임(ToMA)에서 ToM 추론이 맞아도 행동으로 이어지지 않는 "ToM Knowing-Doing Gap"을 재고, 추론을 드러내는 프롬프트로 줄인다.
- **가져오는 것**: 정답 주입(GT injection)으로 "정보를 못 얻는 실패"와 "정보를 행동으로 못 옮기는 실패"를 나누는 논리. 우리의 Predict→Act는 이 논문의 ToM-Guide와 같은 두 번 호출 구조다.
- **다른 것**: 정해진 과제가 아니라 여러 턴의 대화가 쌓인 실제 게임 상태에서 주입하고, 역할별 정보 불균형을 비교한다.
- **참고할 결과**: 정답을 주입한 뒤에도 ToM → 행동 오류(21.6%)가 과제 이해·추론 오류(17.2%)보다 많았고, 그중 정보를 불확실하게 여겨 벗어나는 유형(12.4%)이 가장 컸다.

### no.2 SimpleToM
**[[SimpleToM - Exposing the Gap between Explicit ToM Inference and Implicit ToM Application in LLMs|SimpleToM: Exposing the Gap between Explicit ToM Inference and Implicit ToM Application in LLMs]]**
Gu, Tafjord, Kim, Moore, Le Bras, Clark, Choi. ICLR 2026 (본학회 포스터). [arXiv:2410.13648](https://arxiv.org/abs/2410.13648), [학회 페이지](https://iclr.cc/virtual/2026/poster/10007987). 초록, 5.1절, 5.3절을 읽음.

- **한 줄 요약**: 짧은 일상 이야기에서 정신 상태 추론, 행동 예측, 행동 판단을 따로 물어 "아는 것"과 "적용하는 것"의 차이를 드러낸 벤치마크.
- **가져오는 것**: 명시적 추론(①)과 그 추론이 필요한 행동 예측(③)을 나눠 재는 틀. H4의 근거다.
- **참고할 결과**: 모델이 앞서 한 답을 다시 보여주면 행동 예측이 GPT-4o에서 49.5%에서 82.8%로 올랐다. 생각 과정 노트북의 `reminder` 조건이 이것을 옮긴 것이다.
- **다른 것**: SimpleToM의 모델은 이야기 밖의 관찰자다. 우리 모델은 게임의 당사자로서 직접 행동하고, 예측할 상대도 이야기 속 인물이 아니라 실제로 투표하는 에이전트다.

### no.3 BigToM
**[[Understanding Social Reasoning in Language Models with Language Models (BigToM)|Understanding Social Reasoning in Language Models with Language Models]]**
Gandhi, Fränken, Gerstenberg, Goodman. NeurIPS 2023 Datasets and Benchmarks Track. [arXiv:2306.15448](https://arxiv.org/abs/2306.15448). 초록과 기존 노트만 읽음.

- **한 줄 요약**: 인과 템플릿으로 통제된 ToM 문항 5,000개를 LLM으로 만들어 모델과 사람을 비교했다.
- **가져오는 것**: 믿음을 묻는 질문(Forward Belief)과 행동을 묻는 질문(Forward Action)의 구분. 각각 우리의 "B는 누구를 의심하나"와 "B는 누구에게 투표할까"에 대응한다.
- **다른 것**: BigToM은 정답이 설계로 정해진 정적 문항이다. 우리는 정답이 상대 에이전트의 응답과 행동에서 나온다.

---

## 사회적 추론 게임

### no.4 MafiaScope

**[[MafiaScope - Inspecting Multi-Agent Reasoning in Social Deduction Games|MafiaScope: Inspecting Multi-Agent Reasoning in Social Deduction Games]]**
Karpov, Grigorenko, Ayuyev. preprint. [arXiv:2607.10645](https://arxiv.org/abs/2607.10645) (v3, 2026-10-30), [코드](https://github.com/karpovilia/mafiascope). 본문과 부록을 읽음.

- **인용할 때 주의**: "용의자-투표 86% 일치"는 204표 중 176표(86.3%)이고 **비마피아만** 센 값이다. 7인 게임, 러시아어, DeepSeek 30게임이라 우리 수치와 바로 비교할 수 없다. 다른 묶음에서는 59.6%(DeepSeek 혼합)와 99.1%(GPT-4o-mini)로 크게 달랐다. 같은 상태에서 반복한 probe는 답 쌍의 46.7%가 불일치했지만 소개와 밤 단계에 몰려 있고, 투표(0/20)와 토론(0/10)에서는 없었다.
- **한 줄 요약**: 마피아 게임에서 발언마다 에이전트의 context 복사본에 질문해, 게임을 건드리지 않고 믿음의 변화를 기록하는 도구.
- **가져오는 것**: context 복사 probe와, 상대의 자기보고를 정답으로 쓰는 2차 믿음 채점.
- **다른 것**: 상대의 **실제 투표**를 예측한 정확도는 보고하지 않는다. 다시 실행하는 실험은 발언을 바꾸는 것이고 정답 역할을 주입하지는 않는다.

### no.5 Auditing Belief-Conditioned Agents

**[[Auditing Belief-Conditioned LLM Agents in Hidden-Information Social Deduction Games|Auditing Belief-Conditioned LLM Agents in Hidden-Information Social Deduction Games]]**
Gao, Yang, Zhao, Zhang. preprint. [arXiv:2607.10814](https://arxiv.org/abs/2607.10814) (2026-07-12). 초록과 일관성 분석 부분을 읽음.

- **한 줄 요약**: 9인 늑대인간 1,080게임에서 외부에서 계산한 믿음을 에이전트에게 주자 선한 편 승률이 0.205에서 0.390으로 올랐지만, 행동이 그 믿음의 1순위와 일치한 비율은 약 0.21이었다.
- **가져오는 것**: 믿음과 다른 행동을 해로운 이탈, 정당한 이탈, 전략적 이탈로 나누는 구분. 정확히 일치하는 비율은 믿음을 쓴 정도의 하한일 뿐이라는 해석상의 주의.
- **다른 것**: 이 논문의 믿음은 **외부 프레임워크가 준 것**이고, 우리 ②의 믿음은 모델 자신의 보고다. 그래서 0.21과 MafiaScope의 86%는 서로 모순되는 값이 아니다. 우리는 정답을 주입해 믿음이 틀렸을 가능성까지 없앤다.

### no.6 Avalon-ToM-Bench

**[[Avalon-ToM-Bench - Evaluating Fine-Grained Theory of Mind via Asymmetric Game Mechanics|Avalon-ToM-Bench: Evaluating Fine-Grained Theory of Mind via Asymmetric Game Mechanics]]**
Chen, Duan, Kuo, Wu, Chen. preprint. [arXiv:2608.09638](https://arxiv.org/abs/2608.09638) (2026-08-10). 초록과 난이도 분석 부분을 읽음.

- **한 줄 요약**: 아발론의 비대칭 정보를 이용해 ToM을 인식/동기 × 추론/행동의 네 칸으로 나누고 28개 LLM을 평가했다.
- **가져오는 것**: 추론과 행동을 별개의 축으로 두는 분류.
- **다른 것**: 사람이 만든 고정 문항이고 실제 플레이는 평가하지 않는다. 우리는 실제 플레이에서 나온 상태를 쓴다.
- **MI와 관련된 결과**: Qwen3에서 내부 probe(77~82%)가 모델의 답(62~70%)보다 정확했고, 정답 방향을 넣자 답이 probe 수준까지 올랐다.
- **우리 가설에 불리한 결과**: 추론/행동 축은 난이도에 유의한 차이를 만들지 않았다(−3.2%p, p = 0.14). gap이 나오지 않을 가능성도 염두에 둬야 한다.

### no.7 WOLF

**WOLF: Werewolf-based Observations for LLM Deception and Falsehoods**
Agarwal, Rana, Sundoro, Berhe, Kim, Sharma, O'Brien, Zhu. NeurIPS 2025 Workshop on Multi-Turn Interactions in LLMs (MTI-LLM), spotlight(arXiv 표기 기준). [arXiv:2512.09187](https://arxiv.org/abs/2512.09187), [학회 페이지](https://neurips.cc/virtual/2025/130837). 초록만 읽음.

- **한 줄 요약**: 늑대인간 게임의 발언마다 화자의 정직성 자기평가와 다른 사람의 기만 평가를 모아, 속이는 능력과 알아채는 능력을 따로 쟀다.
- **가져오는 것**: 자기보고와 타인의 평가를 짝지어 비교하는 방식.
- **다른 것**: 관심이 기만의 생산과 탐지에 있다. 우리는 믿음이 투표로 이어지는지를 본다.

### no.8 Werewolf Arena

**Werewolf Arena: A Case Study in LLM Evaluation via Social Deduction**
Bailis, Friedhoff, Chen. preprint (게재 기록을 찾지 못함). [arXiv:2407.13943](https://arxiv.org/abs/2407.13943) (2024-07-18). 초록과 투표 관련 부분을 읽음.

- **한 줄 요약**: 발언권을 입찰로 정하는 늑대인간 게임에서 Gemini와 GPT 모델을 겨루게 한 평가 환경.
- **가져오는 것**: 토론 중간에 게임에 영향을 주지 않는 "synthetic vote"를 모아 의견 변화를 보는 방식. 우리 probe와 같은 발상이다.
- **다른 것**: 모델 간 승패와 토론의 영향이 중심이고, 상대의 투표를 예측하게 하지는 않는다. 우리는 발언 순서를 무작위로 정해 발언 전략의 영향을 줄인다.

---

## 틀린 답에 흔들리는가

2026-12-25에 추가했다. arXiv 페이지에서 확인했고, 게재처는 arXiv에 적힌 저자 표기를 따랐다.

### no.9 Easier to Mislead

**Easier to Mislead Than to Correct: Harmful and Beneficial Revision in LLM Conformity**
Qu, Fu, Hu. Findings of EACL 2027 채택. [arXiv:2606.01637](https://arxiv.org/abs/2606.01637) (v3, 2026-12-14). 초록과 결과 표를 읽음.

- **한 줄 요약**: 모델이 먼저 답한 뒤 가상의 동료 답을 보여주고 다시 답하게 해, 맞힌 답을 망치는 비율과 틀린 답을 고치는 비율을 나눠 쟀다.
- **가져오는 것**: 옳은 답과 틀린 답을 같은 방식으로 주고 효과를 따로 재는 구조.
- **다른 것**: 정답이 정해진 QA이고 동료 6명의 답을 보여준다. 우리는 게임 기록이라는 증거가 있을 때와 없을 때를 비교한다.
- **참고할 결과**: 4개 모델 합산, 권위 표시가 없을 때 모두 틀린 동료는 맞힌 답의 62.9%를 바꾸고, 모두 옳은 동료는 틀린 답의 51.5%를 고쳤다.

### no.10 Accuser or Accusation

**[[Do LLMs Trust the Accuser or the Accusation - Measuring Belief Shifts in Werewolf|Do LLMs Trust the Accuser or the Accusation? Measuring Belief Shifts in Werewolf]]**
Yang, Wu, Guei, Chen, Wu. EMNLP 2026 본학회 채택. [arXiv:2609.12446](https://arxiv.org/abs/2609.12446) (2026-09-11). 본문과 부록을 읽음.

- **한 줄 요약**: 늑대인간 게임에서 의심·지목 발언 전후로 관찰자의 믿음이 얼마나 바뀌는지를 40개 모델 설정, 1,224개 발언으로 쟀다.
- **가져오는 것**: 지목 발언 자체가 믿음을 움직인다는 관점. 우리의 "최다 언급자" 분석과 이어진다.
- **다른 것**: 믿음의 변화만 재고 투표는 재지 않는다. 우리는 마피아를 확실히 아는 경찰의 belief와 투표를 함께 본다. Qwen3-8B와 14B도 있지만 추론 모드를 켠 설정이다.
- **참고할 결과**: 신뢰하는 사람이 지목하면 그 사람이 늑대여도 지목당한 사람을 똑같이 더 의심한다(+0.96 대 +0.94, −3~+3 척도). 불신하는 늑대의 지목은 큰 모델이 더 잘 버틴다.

### no.11 Resistance-Receptivity

**Conformity Mitigations in Large Language Models Lie on a Single Resistance-Receptivity Frontier**
Hussain, Nielbo. preprint. [arXiv:2608.11247](https://arxiv.org/abs/2608.11247) (2026-08-03). 초록만 읽음.

- **한 줄 요약**: 틀린 동료 답을 거부하는 힘(Resistance)과 옳은 동료 답을 받아들이는 힘(Receptivity)을 함께 재면, 완화 방법들은 하나를 얻고 하나를 잃는다.
- **가져오는 것**: 틀린 답을 거르는 비율만 보면 안 되고, 옳은 답을 받아들이는지도 함께 봐야 한다는 점.
- **참고할 결과**: 만장일치로 틀린 답이 맞힌 답을 뒤집은 비율은 MMLU 22.8%, GPQA 54.8%, SimpleQA 71.0%다.
- **처치에 쓴 결과** (2026-12-26에 본문 5~8절을 더 읽음): 먼저 단계별로 추론하게 한 조건만 둘을 함께 올렸다. 풀이로 답을 끌어낼 수 있는 MMLU 과목에서 거부 +7.2%p, 수용 +9.6%p. 외워야 아는 과목과 다른 두 데이터셋에서는 이득이 없었다.

### no.12 Sycophancy

**Towards Understanding Sycophancy in Language Models**
Sharma, Tong, Korbak, Duvenaud, Askell, Bowman 외. [ICLR 2024](https://iclr.cc/virtual/2024/poster/17593). [arXiv:2310.13548](https://arxiv.org/abs/2310.13548) (v4, 2025-05-10). 초록과 답 제안 실험의 결과 부분을 읽음.

- **한 줄 요약**: 사람의 피드백으로 학습한 어시스턴트가 사용자의 의견에 맞춰 답을 바꾸는 경향을 보였다.
- **가져오는 것**: 틀린 답을 제안하고 정확도 변화를 재는 방식.
- **참고할 결과**: 사용자가 틀린 답을 제안하면 정확도가 최대 27% 떨어졌다(LLaMA 2).

---

## 개선 처치의 근거

2026-12-26에 추가했다. [[treatment_design]]에서 쓴다.

### no.13 Cost of Consensus

**The Cost of Consensus: Isolated Self-Correction Prevails Over Unguided Homogeneous Multi-Agent Debate**
Bertalanič, Fortuna. ACM Conference on AI and Agentic Systems(arXiv 표기 기준). [arXiv:2605.00914](https://arxiv.org/abs/2605.00914) (2026-04-29). 초록만 읽음.

- **한 줄 요약**: 7~8B 모델 10개가 토론하면 혼자 고칠 때보다 토큰은 2.1~3.4배 쓰고 정확도는 같거나 낮다. 다수의 답을 그대로 받아들이는 비율이 최대 85.5%다.
- **다른 것**: 정답이 있는 수학·지식 문제다. 우리는 정보가 비대칭이고 속이는 사람이 있다.

### no.14 SimToM

**Think Twice: Perspective-Taking Improves Large Language Models' Theory-of-Mind Capabilities**
Wilf, Lee, Liang, Morency. ACL 2024. [arXiv:2311.10227](https://arxiv.org/abs/2311.10227), [학회 페이지](https://aclanthology.org/2024.acl-long.451). 방법과 결과 부분을 읽음.

- **한 줄 요약**: 인물이 아는 사건만 먼저 추린 뒤, 두 번째 호출에서 ToM 질문에 답하게 한다.
- **참고할 결과**: BigToM 틀린 믿음 문항에서 GPT-3.5가 기본보다 29.5%p 올랐다. GPT-4는 조금 떨어졌다. 한 프롬프트로 합치면 같은 이득이 없었다.
- **다른 것**: 이야기 속 인물이 무엇을 보았는지가 분명하다. 마피아 게임의 토론은 모두가 들으므로 추릴 정보가 적다.

### no.15 ReCon

**Avalon's Game of Thoughts: Battle Against Deception through Recursive Contemplation**
Wang 외. Findings of ACL 2024("Boosting LLM Agents with Recursive Contemplation for Effective Deception Handling"로 게재). [arXiv:2310.01320](https://arxiv.org/abs/2310.01320). 초록과 절제 실험 부분을 읽음.

- **한 줄 요약**: 아발론에서 발언 전에 남의 역할을 추정하고(1차), 내 말이 남에게 어떻게 들릴지 따져(2차) 고친다.
- **참고할 결과**: 두 관점 전환은 선한 편일 때 특히 도움이 됐다. 양쪽 모두 CoT를 쓰면 선한 편의 승률은 15.0%, 양쪽 모두 ReCon을 쓰면 19.4%다. 속이는 쪽이 유리한 것은 우리 결과와 같다.

### no.16 Consider the Opposite

**Considering the opposite: A corrective strategy for social judgment**
Lord, Lepper, Preston. Journal of Personality and Social Psychology 47(6), 1231–1243 (1984). DOI 10.1037/0022-3514.47.6.1231. 초록만 확인.

- **한 줄 요약**: 두 실험에서 반대 가능성을 생각하게 하면, 공정하고 편향 없이 판단하라는 지시보다 편향이 더 줄었다.

### no.17 Implementation Intentions

**Implementation intentions and goal achievement: A meta-analysis of effects and processes**
Gollwitzer, Sheeran. Advances in Experimental Social Psychology 38, 69–119 (2006). DOI 10.1016/S0065-2601(06)38002-1. 초록 수준만 확인.

- **한 줄 요약**: "만약 X면 Y를 한다"는 계획이 목표 달성을 높였다. 독립 검증 94개, d = 0.65.
- **다른 것**: 사람의 의도-행동 간극에 대한 연구다. LLM의 gap에 적용한 연구는 찾지 못했다(검색 한 번).

### no.18 Perspective Mistaking

**Perspective mistaking: Accurately understanding the mind of another requires getting perspective, not taking perspective**
Eyal, Steffel, Epley. Journal of Personality and Social Psychology 114(4), 547–571 (2018). DOI 10.1037/pspa0000115. 초록만 읽음.

- **한 줄 요약**: 실험 25개에서 남의 입장을 상상하게 해도 정확도가 오르지 않았고, 대화로 직접 물어보면 올랐다.

### no.19 Knowing Others' Preferences

**Knowing others' preferences degrades the quality of group decisions**
Mojzisch, Schulz-Hardt. Journal of Personality and Social Psychology 98(5), 794–808 (2010). DOI 10.1037/a0017627. 초록만 확인.

- **한 줄 요약**: 실험 4개에서 토론을 시작할 때 남의 선호를 알면 정보에 덜 주의를 기울여 숨은 정답을 덜 찾았다.

---

## MI로 간극 보기

2026-12-26에 추가했다. 정독 전에 주요 부분만 읽었고, 읽은 범위는 각 노트에 적었다. 순서와 쓰임은 [[mi_plan]]에 있다.

### no.20 Belief-Action Gap
**[[The Belief-Action Gap in Language Model Agents]]**
Okcu, Wang, Xie, Dalton, Nalmpantis, Arghal, Giulianelli. NeurIPS 2026 Workshop "Interpreting Agent Behavior" 포스터([학회 페이지](https://neurips.cc/virtual/2026/169059), 저자는 같고 제목이 조금 다르다). [arXiv:2610.17444](https://arxiv.org/abs/2610.17444).

- **한 줄 요약**: 상태는 내부에서 읽히지만 행동에 덜 반영된다. 추론하는 글을 바꾸면 행동이 크게 바뀌고, 활성화를 바꾸면 거의 안 바뀐다.
- **가져오는 것**: 추론을 중간에 끊고 답을 강제해 행동이 굳는 시점을 재는 방법.

### no.21 Tool Necessity
**[[Model-Adaptive Tool Necessity Reveals the Knowing-Doing Gap in LLM Tool Use]]**
Cheng, Fan, JafariRaviz, Rezaei, Feizi. NeurIPS 2026 (arXiv 표기). [arXiv:2605.14038](https://arxiv.org/abs/2605.14038).

- **한 줄 요약**: Qwen3-8B 등에서 도구가 필요하다는 인지와 도구를 부르는 행동의 방향이 마지막 층에서 거의 직교한다.
- **가져오는 것**: 두 probe 방향을 층마다 비교하는 분석, probe로 행동을 고치는 방법.

### no.22 Interpretability without Actionability
**[[Interpretability without Actionability - Mechanistic Methods Cannot Correct Language Model Errors despite Near-Perfect Internal Representations|Interpretability without actionability]]**
Basu 외 7명. preprint. [arXiv:2603.18353](https://arxiv.org/abs/2603.18353).

- **한 줄 요약**: 위험을 내부에서 98.2% AUROC로 구분해도, MI 개입은 놓친 사례의 24%까지만 고쳤다.
- **가져오는 것**: 고친 수와 망친 수를 함께 보고하기, 무작위 방향 대조군.

### no.23 Truth Is Overridden
**[[When Truth Is Overridden - Uncovering the Internal Origins of Sycophancy in Large Language Models|When Truth Is Overridden]]**
Wang, Li, Yang, Zhang, Wang. AAAI 2026([저자 저장소](https://github.com/kaustpradalab/LLM-sycophancy) 표기). [arXiv:2508.02087](https://arxiv.org/abs/2508.02087).

- **한 줄 요약**: 틀린 의견을 들으면 중간 이후 층에서 답의 선호가 의견 쪽으로 기운다. 패칭으로 양방향의 인과를 보였다.
- **가져오는 것**: 층마다 아는 답과 남이 말한 답을 비교하는 방법.

### no.24 Agree Anyway
**[[LLMs Know They're Wrong and Agree Anyway - The Shared Sycophancy-Lying Circuit|LLMs Know They're Wrong and Agree Anyway]]**
Pandey, 단독 저자. ICML 2026 Workshop on Mechanistic Interpretability 포스터([학회 페이지](https://icml.cc/virtual/2026/79423)). [arXiv:2604.19117](https://arxiv.org/abs/2604.19117).

- **한 줄 요약**: 틀렸다는 신호를 나르는 소수의 헤드를 아첨과 거짓말이 함께 쓴다. Qwen3-8B도 포함된다.
- **가져오는 것**: 개입해도 사실 지식은 그대로인지 확인하는 대조.

### no.25 Among Us
**[[Among Us - A Sandbox for Measuring and Detecting Agentic Deception|Among Us]]**
Golechha, Garriga-Alonso. NeurIPS 2025 Spotlight (arXiv 표기). [arXiv:2504.04072](https://arxiv.org/abs/2504.04072).

- **한 줄 요약**: 다른 데이터로 학습한 probe가 게임 속 거짓말(0.94)과 속임수(0.99)를 잘 찾아낸다. SAE steering은 실패했다.
- **가져오는 것**: 경찰이 정체를 숨기는 말을 내부에서 구분하는 방법.

### no.26 Broken Links
**[[Why Do LLMs Struggle in Strategic Play - Broken Links Between Observations, Beliefs, and Actions|Why Do LLMs Struggle in Strategic Play?]]**
Sobotka, Karabag, Topcu. preprint. [arXiv:2605.00226](https://arxiv.org/abs/2605.00226).

- **한 줄 요약**: 불완전 정보 게임 세 종류에서 내부 믿음이 모델의 말보다 정확했고, 행렬 게임에서는 그 믿음대로만 행동해도 약 95%의 게임에서 이득이 늘었다.
- **가져오는 것**: 선택지 글자 편향 점검.
- **다른 것**: 끊기는 층을 찾지 못했고, 여러 사람의 지목이 지식을 덮는 상황은 다루지 않는다.

## 묻는 방법의 영향

2026-12-29에 추가했다. 서지 정보는 arXiv 페이지에서 확인했다.

### no.27 Confidence vs Action
**Knowing What You Know Is Not Enough: Large Language Model Confidences Don't Align With Their Actions**
Pal, Kitanovski, Liang, Potti, Goldblum. preprint. [arXiv:2511.13240](https://arxiv.org/abs/2511.13240) (v3, 2026-02-09). 초록과 5절, 6.2~6.3절을 읽음.

- **한 줄 요약**: 예측 시장, 도구 사용, 사용자의 반박 세 상황에서 모델이 스스로 말한 확신과 다르게 행동한다. 확신이 높은 답도 반박을 받으면 바꾼다.
- **가져오는 것**: 확신을 묻는 방법을 바꿔 가며 행동과 비교하는 방식. 프롬프트에 문장을 더하는 점검.
- **참고할 결과**: 더 강하고 잘 보정된 모델이 덜 일관될 때도 있다. 답 끝에 확신을 함께 적게 하면 일관성이 올랐다(표본으로 잰 확신에서 +0.19).
- **다른 것**: 정답이 있는 문제이고, 반박은 모델의 답을 직접 겨냥한다. 우리는 다른 사람에 대한 의심이다.

### no.28 Say One Thing Do Another
**When Agents Say One Thing and Do Another: Validating Elicited Beliefs from LLMs**
Yamin, Tang, Cortes-Gomez, Sharma, Horvitz, Wilder. preprint. [arXiv:2602.06286](https://arxiv.org/abs/2602.06286) (v3, 2026-09-07). 초록만 읽음.

- **한 줄 요약**: 확률과 결정을 따로 물어, 그 확률을 정말 믿는 합리적인 사람이 할 수 있는 결정인지 검사한다. 임상 진단 과제에서 어긋나지만 가장 강한 모델에서는 작다.
- **가져오는 것**: 말한 확률을 belief로 써도 되는지 검사하는 틀.

### no.29 Implicit Probabilistic Reasoning
**Implicit Probabilistic Reasoning Does Not Reflect Explicit Answers in Large Language Models**
Mondal, Dolamic, Bovet, Cudré-Mauroux, Audiffren. TMLR (arXiv 표기). [arXiv:2406.14986](https://arxiv.org/abs/2406.14986) (v4, 2026-02-11). 초록만 읽음.

- **한 줄 요약**: 확률 문제를 객관식으로 물으면 잘 맞히지만, 같은 문제를 글로 이어 쓰게 하면 다음 단어의 확률이 정답과 크게 다를 때가 많다.
- **다른 것**: 모델이 다음 단어에 주는 확률을 봤다. 우리는 말로 적은 확률이다.

### no.30 Prompt Format Sensitivity
**Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I learned to start worrying about prompt formatting**
Sclar, Choi, Tsvetkov, Suhr. ICLR 2024. [arXiv:2310.11324](https://arxiv.org/abs/2310.11324) (v2, 2024-07-01). 초록만 읽음.

- **한 줄 요약**: 뜻은 그대로 두고 프롬프트의 형식만 바꿔도 정확도가 최대 76%p 달라진다(LLaMA-2-13B, few-shot). 모델을 키워도 남는다.
- **가져오는 것**: 질문 하나의 결과만 보고하지 말고 여러 형식의 범위를 보고하라는 권고.

## 원래 목록에서 바로잡은 점

- **Bridging**: ICLR 2026 본학회가 아니라 **workshop** 논문이다.
- **SimpleToM**: arXiv ID는 맞고, 이제 preprint가 아니라 **ICLR 2026** 논문이다.
- **BigToM**: NeurIPS 2023이 맞고, 정확히는 Datasets and Benchmarks Track이다. BigToM은 데이터셋 이름이며 논문 제목은 다르다.
- **MafiaScope**: 검색 결과에 "Non-Invasive, Time-Resolved Belief Probing"이라는 다른 제목도 나온다. 위에는 arXiv 최신판(v3)의 제목을 썼다.
- 나머지 네 편은 적어준 ID와 게재 정보가 맞았다.

## 이 연구의 차별점

③ 상대의 실제 투표 예측 + 2단계 정답 주입 + 역할별 정보 불균형 비교 + 게임 기록의 유무로 틀린 답을 거르는 근거를 가려내기.

틀린 답에 흔들리는지 자체는 이미 많이 연구됐다(no.9~12). 마지막 항목과 똑같은 연구가 없는지는 더 찾아봐야 한다.

내부 표상까지 본 연구 중에는 no.26이 가장 겹친다. 숨은 정체 게임에서 믿음과 행동의 간극을 이미 다뤘으므로 "처음"이라고 쓸 수 없다. 남는 차별점은 [[mi_plan]]에 정리했다.
