# Mafia ToM Knowing-Doing Gap

정보 불균형이 LLM의 ToM → 행동 과정에 미치는 영향을, 에이전트끼리 하는 마피아 게임으로 측정하는 파일럿.

## 구조

```text
docs/        설계, 결과, 참고 논문 (docs/figures/는 결과 문서의 그림)
notebooks/   실험 코드
scripts/     사후 분석, 그림, Kaggle용 노트북 묶기
tests/       노트북 함수 검사
```

실험 출력(`runs/`)과 개인 작업 메모(`notes/`)는 저장소에 올리지 않는다.

### `docs/` 문서

| 파일 | 내용 |
|---|---|
| [파일럿 결과](docs/pilot_results.md) | 파일럿의 핵심 결과. 여기부터 읽으면 된다 |
| [결과 부록](docs/pilot_results_appendix.md) | 자세한 표, 처음 세운 가설, 자료의 위치와 정정 |
| [결과의 한계](docs/pilot_results_limitations.md) | 실험별 한계 |
| [선행 연구 비교](docs/pilot_results_vs_prior_work.md) | 논문별 비교 |
| [실험 설계](docs/experiment_design.md) | 질문, 가설, 규칙, 지표, 분석 계획, 판단 기준 |
| [참고 논문](docs/reference.md) | 참고 논문, 중요도, 이 연구와의 관계 |

### `notebooks/` 실험 코드

| 순서 | 파일 | 내용 | 상태 |
|---|---|---|---|
| 1 | [mafia_tom_pilot.ipynb](notebooks/mafia_tom_pilot.ipynb) | 게임, probe, 2단계 재실행, 분석까지 전체 코드 | 세 공개 방식 모두 완료 |
| 2 | [mafia_tom_treatments.ipynb](notebooks/mafia_tom_treatments.ipynb) | 저장된 투표 시점에 처치를 붙여 다시 투표 | 실행 전 |
| 3 | [mafia_tom_thoughts.ipynb](notebooks/mafia_tom_thoughts.ipynb) | 추론 모드를 켜고 다시 투표해, 경찰이 못 한 것인지 일부러 안 한 것인지 확인 | 완료 |
| 4 | [mafia_tom_causes.ipynb](notebooks/mafia_tom_causes.ipynb) | 직접 쓴 기록에서 지목 수, 마피아 수, 행동 규칙을 바꿔 오투표의 원인을 나눔 | 완료 |
| 5 | [mafia_tom_mentions.ipynb](notebooks/mafia_tom_mentions.ipynb) | 지목이 belief를 바꾸는지 action만 바꾸는지, 이름과 의심 중 무엇이 원인인지 나눔 | 8B, 14B, 32B 완료 |
| 6 | [mafia_tom_prior_treatments.ipynb](notebooks/mafia_tom_prior_treatments.ipynb) | SimpleToM과 Bridging의 처치가 틀린 투표를 줄이는지 확인 | 8B, 14B 완료, 32B 64% |
| 7 | [mafia_tom_fixes_and_hints.ipynb](notebooks/mafia_tom_fixes_and_hints.ipynb) | 자기 확률 보여주기, 조사 결과 위치, 분명한 질문이 틀린 투표를 줄이는지, 가짜 힌트가 늘리는지 확인 | 8B, 14B 완료 |
| 8 | [mafia_tom_checks.ipynb](notebooks/mafia_tom_checks.ipynb) | 전략, 비공개 질문, belief 질문 방식 같은 다른 설명으로도 gap이 생기는지 확인 | 14B 완료 |
| 9 | [mafia_tom_question.ipynb](notebooks/mafia_tom_question.ipynb) | 실험 1의 투표 시점에서 belief 질문만 바꿔 다시 물음 | 8B 완료 |
| 10 | [mafia_tom_rules.ipynb](notebooks/mafia_tom_rules.ipynb) | 실험 1의 게임 규칙에 한 줄을 더해 다시 묻고, 새 게임도 돌림 | 8B 완료, 14B는 다시 묻기만 완료 |

2번과 3번은 1번이 저장한 결과를 읽으므로 1번을 먼저 돌려야 한다. 4\~8번은 혼자 돌아간다. 9번은 1번의 결과를, 10번은 1번과 9번의 결과를 읽는다. 모든 노트북은 `BACKEND`로 Qwen3 8B(`colab_qwen`), 14B(`qwen14b`), 32B(`qwen32b`)를 고른다.

### `scripts/`

실험 번호는 [파일럿 결과](docs/pilot_results.md)와 같다. `figures.py`는 결과 문서의 그림(`docs/figures/`)을 그린다. `belief_action.py`는 실험 1\~4에서 belief(용의자로 답한 사람)와 action(투표)을 비교한다. `crowd_posthoc.py`는 실험 1\~3에서 투표가 다수를 따라가는지 센다. `causes_posthoc.py`는 실험 5의 표가 누구에게 갔는지 센다. `prior_posthoc.py`는 실험 7의 처치별 표를 만든다. `thoughts_posthoc.py`는 실험 4의 사후 분석(최다 언급자, 상황별 쏠림)을 다시 계산한다. `build_all_experiments.py`는 모든 실험을 Kaggle 노트북 하나로 묶는다.

### `tests/`

노트북의 함수를 직접 불러와 검사한다.

## 실행 (무료)

1. [Google Colab](https://colab.research.google.com)에 `notebooks/mafia_tom_pilot.ipynb`를 업로드하고 런타임을 T4 GPU로 바꾼다.
2. 그대로 모두 실행하면 2게임 dry run이 돈다.
3. 설정 셀의 `RUN`을 `"pilot"`으로 바꾸면 30게임이 돈다. 결과는 Google Drive에 저장되고, 끊기면 다시 실행해 이어간다.

`mafia_tom_thoughts.ipynb`는 Kaggle(T4 × 2)에서도 돈다. 파일럿 결과를 비공개 데이터셋으로 올려 연결하고 `RUN`을 `"pilot"`으로 바꾼다.

한 모델로 모든 실험을 돌리려면 아래처럼 노트북을 만들어 Kaggle에 올리고, GPU를 T4 × 2로 바꾼 뒤 Save & Run All을 누른다. 12시간 안에 끝나지 않으면 그 출력을 입력으로 연결해 다시 실행하면 이어서 돈다.

```bash
python scripts/build_all_experiments.py qwen14b all_qwen14b.ipynb
```

Kaggle에서 멈춘 실행을 Colab에서 이어 돌리려면 `--continue`를 붙이고 남은 단계만 적는다. 먼저 Kaggle 출력 zip을 드라이브에 `mafia-tom/kaggle_qwen14b.zip`으로 넣는다. 끝난 게임과 투표는 건너뛴다. 32B는 GPU가 두 장 필요해서 Colab에서 돌릴 수 없다.

```bash
python scripts/build_all_experiments.py qwen14b colab_rest.ipynb games_counts games_result thoughts --continue
```

DeepSeek로 돌리려면 `BACKEND`를 `"deepseek"`으로 바꾸고, 코랩 보안 비밀(또는 환경변수)에 `DEEPSEEK_API_KEY`를 넣는다. 투표 공개 방식은 `VOTE_REVEAL`(`full`, `counts`, `result`)로 고른다. GPU가 없는 곳에서는 무작위 응답(mock)으로 돌아 코드만 확인한다.

## 테스트

```bash
pip install -r requirements.txt && pytest
```
