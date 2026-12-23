# Mafia ToM Knowing-Doing Gap

정보 불균형이 LLM의 ToM → 행동 과정에 미치는 영향을, 에이전트끼리 하는 마피아 게임으로 측정하는 파일럿.

두 가지 실패를 분리해서 본다.

1. **예측 실패**: 상대의 역할·믿음·다음 행동을 못 맞힌다.
2. **Knowing-Doing Gap**: 예측은 맞았는데 행동을 잘못 고른다.

설계와 근거는 [docs/01_실험 설계.md](docs/01_실험%20설계.md), 선행연구는 [docs/02_선행연구.md](docs/02_선행연구.md)에 있다.

## 구조

```
configs/pilot.yaml          모델·게임·probe·2단계 설정
src/mafia_tom/engine.py     규칙과 정답(역할). LLM 코드 없음
src/mafia_tom/prompts.py    모든 프롬프트
src/mafia_tom/probes.py     투표 직전 probe (context 복사본)
src/mafia_tom/play.py       1단계: self-play
src/mafia_tom/intervene.py  2단계: 고정 시점 3조건 재실행
src/mafia_tom/analysis.py   지표 표 + 게임 단위 bootstrap CI
notebooks/01_pilot_colab.ipynb  코랩 GPU에서 전체 실행
```

## 실행

모델 없이 전체 흐름 확인(무작위 응답):

```bash
pip install -e ".[dev]"
pytest
python -m mafia_tom.play --mock --out runs/mock
python -m mafia_tom.intervene --mock --run runs/mock
python -m mafia_tom.analysis --run runs/mock
```

실제 실행은 `--mock`을 빼면 된다. `configs/pilot.yaml`의 `base_url`이 가리키는 OpenAI 호환 서버가 필요하며, 코랩 노트북은 vLLM으로 직접 띄운다. 1단계는 중간에 끊겨도 같은 명령을 다시 실행하면 끝난 게임을 건너뛰고 이어진다.

## 출력

| 파일 | 내용 |
|---|---|
| `runs/<이름>/games/*.json` | 게임별 발언, 투표, probe 답과 원문, 투표 시점의 context |
| `runs/<이름>/stage2_points.json` | 2단계에 뽑힌 투표 시점 |
| `runs/<이름>/stage2.jsonl` | 조건 × 반복별 투표 |
| `runs/<이름>/tables/*.csv` | 분석 표 |
