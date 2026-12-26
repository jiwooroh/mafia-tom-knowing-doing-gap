# Mafia ToM Knowing-Doing Gap

정보 불균형이 LLM의 ToM → 행동 과정에 미치는 영향을, 에이전트끼리 하는 마피아 게임으로 측정하는 파일럿.

## 구조

### `docs/` 문서

| 파일 | 내용 |
|---|---|
| [실험 설계](docs/실험%20설계.md) | 질문, 가설, 규칙, 지표, 분석 계획, 판단 기준 |
| [결과](docs/결과.md) | 파일럿 결과와 선행 연구 비교 |
| [개선 설계](docs/개선%20설계.md) | 드러난 한계, 효과가 알려진 처치, 다른 연구 아이디어 |
| [MI 계획](docs/MI%20계획.md) | 간극이 모델 안의 어디서 생기는지 찾는 계획과 읽는 순서 |
| [reference](docs/reference.md) | 참고 논문 26편, 중요도, 이 연구와의 관계 |

### `notebooks/` 실험 코드

| 순서 | 파일 | 내용 | 상태 |
|---|---|---|---|
| 1 | [mafia_tom_pilot.ipynb](notebooks/mafia_tom_pilot.ipynb) | 게임, probe, 2단계 재실행, 분석까지 전체 코드 | 전체 공개·득표수만 완료, 결과만 진행 중 |
| 2 | [mafia_tom_treatments.ipynb](notebooks/mafia_tom_treatments.ipynb) | 저장된 투표 시점에 처치를 붙여 다시 투표 | 실행 전 |
| 3 | [mafia_tom_thoughts.ipynb](notebooks/mafia_tom_thoughts.ipynb) | 추론 모드를 켜고 다시 투표해, 경찰이 못 한 것인지 일부러 안 한 것인지 확인 | 실행 전 |

2번과 3번은 1번이 저장한 결과를 읽으므로 1번을 먼저 돌려야 한다.

### `tests/`

노트북의 함수를 직접 불러와 검사한다.

## 실행 (무료)

1. [Google Colab](https://colab.research.google.com)에 `notebooks/mafia_tom_pilot.ipynb`를 업로드하고 런타임을 T4 GPU로 바꾼다.
2. 그대로 모두 실행하면 2게임 dry run이 돈다.
3. 설정 셀의 `RUN`을 `"pilot"`으로 바꾸면 30게임이 돈다. 결과는 Google Drive에 저장되고, 끊기면 다시 실행해 이어간다.

DeepSeek로 돌리려면 `BACKEND`를 `"deepseek"`으로 바꾸고, 코랩 보안 비밀(또는 환경변수)에 `DEEPSEEK_API_KEY`를 넣는다. 투표 공개 방식은 `VOTE_REVEAL`(`full`, `counts`, `result`)로 고른다. GPU가 없는 곳에서는 무작위 응답(mock)으로 돌아 코드만 확인한다.

## 테스트

```bash
pip install pytest numpy pandas && pytest
```
