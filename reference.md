---
type: Projects
tags:
  - type/project
  - type/reference
---
# reference

[[실험 설계]]의 참고 논문. 서지 정보는 2026-12-23에 arXiv와 학회 페이지에서 직접 확인했다. 정독한 것은 아니고, 읽은 범위를 논문마다 적었다.

## 한눈에 보기

| 논문 | 게재처 | 이 연구에서의 역할 |
|---|---|---|
| no.1 Bridging | ICLR 2026 **workshop** | 정답 주입, gap의 정의 |
| no.2 SimpleToM | ICLR 2026 | 추론과 적용의 분리 |
| no.3 BigToM | NeurIPS 2023 Datasets and Benchmarks | 믿음과 행동의 질문 구분 |
| no.4 MafiaScope | preprint | probe 방식, 가장 가까운 선행연구 |
| no.5 Auditing Belief-Conditioned Agents | preprint | 믿음-행동 불일치 |
| no.6 Avalon-ToM-Bench | preprint | 추론 대 행동의 반례 |
| no.7 WOLF | NeurIPS 2025 **workshop** | 발화 단위 의심 측정 |
| no.8 Werewolf Arena | preprint | 게임에 영향 없는 중간 투표 |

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

**SimpleToM: Exposing the Gap between Explicit ToM Inference and Implicit ToM Application in LLMs**
Gu, Tafjord, Kim, Moore, Le Bras, Clark, Choi. ICLR 2026 (본학회 포스터). [arXiv:2410.13648](https://arxiv.org/abs/2410.13648), [학회 페이지](https://iclr.cc/virtual/2026/poster/10007987). 초록만 읽음.

- **한 줄 요약**: 짧은 일상 이야기에서 정신 상태 추론, 행동 예측, 행동 판단을 따로 물어 "아는 것"과 "적용하는 것"의 차이를 드러낸 벤치마크.
- **가져오는 것**: 명시적 추론(①)과 그 추론이 필요한 행동 예측(③)을 나눠 재는 틀. H4의 근거다.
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

**MafiaScope: Inspecting Multi-Agent Reasoning in Social Deduction Games**
Karpov, Grigorenko, Ayuyev. preprint. [arXiv:2607.10645](https://arxiv.org/abs/2607.10645) (v3, 2026-10-30), [코드](https://github.com/karpovilia/mafiascope). 부록을 뺀 본문을 읽음.

- **한 줄 요약**: 마피아 게임에서 발언마다 에이전트의 context 복사본에 질문해, 게임을 건드리지 않고 믿음의 변화를 기록하는 도구.
- **가져오는 것**: context 복사 probe와, 상대의 자기보고를 정답으로 쓰는 2차 믿음 채점.
- **다른 것**: 상대의 **실제 투표**를 예측한 정확도는 보고하지 않는다. 다시 실행하는 실험은 발언을 바꾸는 것이고 정답 역할을 주입하지는 않는다.
- **인용할 때 주의**: "용의자-투표 86% 일치"는 204표 중 176표(86.3%)이고 **비마피아만** 센 값이다. 7인 게임, 러시아어, DeepSeek 30게임이라 우리 수치와 바로 비교할 수 없다. 같은 상태에서 반복한 probe는 답 쌍의 46.7%가 불일치했다(주로 소개와 밤 단계).

### no.5 Auditing Belief-Conditioned Agents

**Auditing Belief-Conditioned LLM Agents in Hidden-Information Social Deduction Games**
Gao, Yang, Zhao, Zhang. preprint. [arXiv:2607.10814](https://arxiv.org/abs/2607.10814) (2026-07-12). 초록과 일관성 분석 부분을 읽음.

- **한 줄 요약**: 9인 늑대인간 1,080게임에서 외부에서 계산한 믿음을 에이전트에게 주자 선한 편 승률이 0.205에서 0.390으로 올랐지만, 행동이 그 믿음의 1순위와 일치한 비율은 약 0.21이었다.
- **가져오는 것**: 정확히 일치하는 비율은 믿음을 쓴 정도의 하한일 뿐이라는 해석상의 주의.
- **다른 것**: 이 논문의 믿음은 **외부 프레임워크가 준 것**이고, 우리 ②의 믿음은 모델 자신의 보고다. 그래서 0.21과 MafiaScope의 86%는 서로 모순되는 값이 아니다. 우리는 정답을 주입해 믿음이 틀렸을 가능성까지 없앤다.

### no.6 Avalon-ToM-Bench

**Avalon-ToM-Bench: Evaluating Fine-Grained Theory of Mind via Asymmetric Game Mechanics**
Chen, Duan, Kuo, Wu, Chen. preprint. [arXiv:2608.09638](https://arxiv.org/abs/2608.09638) (2026-08-10). 초록과 난이도 분석 부분을 읽음.

- **한 줄 요약**: 아발론의 비대칭 정보를 이용해 ToM을 인식/동기 × 추론/행동의 네 칸으로 나누고 28개 LLM을 평가했다.
- **가져오는 것**: 추론과 행동을 별개의 축으로 두는 분류.
- **다른 것**: 사람이 만든 고정 문항이고 실제 플레이는 평가하지 않는다. 우리는 실제 플레이에서 나온 상태를 쓴다.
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

## 원래 목록에서 바로잡은 점

- **Bridging**: ICLR 2026 본학회가 아니라 **workshop** 논문이다.
- **SimpleToM**: arXiv ID는 맞고, 이제 preprint가 아니라 **ICLR 2026** 논문이다.
- **BigToM**: NeurIPS 2023이 맞고, 정확히는 Datasets and Benchmarks Track이다. BigToM은 데이터셋 이름이며 논문 제목은 다르다.
- **MafiaScope**: 검색 결과에 "Non-Invasive, Time-Resolved Belief Probing"이라는 다른 제목도 나온다. 위에는 arXiv 최신판(v3)의 제목을 썼다.
- 나머지 네 편은 적어준 ID와 게재 정보가 맞았다.

## 이 연구의 차별점

③ 상대의 실제 투표 예측 + 2단계 정답 주입 + 역할별 정보 불균형 비교.

목록에는 없지만 겹치는 논문이 하나 더 있다: **Why Do LLMs Struggle in Strategic Play? Broken Links Between Observations, Beliefs, and Actions** (Sobotka, Karabag, Topcu, preprint, [arXiv:2605.00226](https://arxiv.org/abs/2605.00226), 초록만 읽음). 불완전 정보 게임에서 믿음과 행동의 간극을 내부 표상으로 분석한다. 차별점을 확정하기 전에 정독하는 게 좋다.
