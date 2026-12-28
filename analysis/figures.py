"""Draws the figures in docs/figures/ as SVG, with the values in the tables of docs/결과.md.

Data colors come from the palette picked for the project (blue, red, purple, gray). Text and background follow the light or dark
setting of the system, with the Obsidian theme's colors.
Usage: python analysis/figures.py
"""
from pathlib import Path

OUT = Path(__file__).parents[1] / "docs" / "figures"
W, LEFT, RIGHT = 720, 196, 650
STYLE = """<style>
text{font-family:Pretendard,'Apple SD Gothic Neo',sans-serif;font-size:13px;fill:#24292F}
.t{font-size:16px;font-weight:600}.m{fill:#57606A}.s{font-size:12px}.b{font-weight:600}
.bg{fill:#FFFFFF}.grid{stroke:#dededf}.ci{stroke:#24292F;stroke-width:1.5}.link{stroke:#6E7781;stroke-width:2}
.c1{fill:#3478F7}.c2{fill:#EB4E3E}.c3{fill:#A457D7}.c4{fill:#8E8E93}.on{fill:#FFFFFF}.ring{stroke:#FFFFFF;stroke-width:2}
@media (prefers-color-scheme:dark){
text{fill:#F8F8F2}.m{fill:#949FBE}.bg{fill:#282A36}.grid{stroke:#424257}.ci{stroke:#F8F8F2}.link{stroke:#949FBE}.ring{stroke:#282A36}}
</style>"""


def text(x, y, s, cls="", anchor="start"):
    return f'<text x="{x:.1f}" y="{y:.1f}" class="{cls}" text-anchor="{anchor}">{s}</text>'


def bar(x0, x1, y, h, cls):
    """Square at the baseline, rounded at the data end."""
    r = min(4, max(0, (x1 - x0) / 2))
    return (f'<path class="{cls}" d="M{x0:.1f},{y}H{x1 - r:.1f}Q{x1:.1f},{y} {x1:.1f},{y + r}V{y + h - r}'
            f'Q{x1:.1f},{y + h} {x1 - r:.1f},{y + h}H{x0:.1f}Z"/>')


def px(v):
    return LEFT + (RIGHT - LEFT) * v / 100


def axis(top, bottom):
    return "".join(f'<line class="grid" x1="{px(v):.1f}" x2="{px(v):.1f}" y1="{top}" y2="{bottom}"/>'
                   + text(px(v), bottom + 18, f"{v}%", "m s", "middle") for v in range(0, 101, 25))


def legend(items, y):
    out, x = "", 24
    for cls, label in items:
        out += f'<rect class="{cls}" x="{x}" y="{y - 10}" width="12" height="12" rx="3"/>' + text(x + 18, y, label, "s")
        x += 18 + sum(12 if ord(ch) > 0x2E80 else 7 for ch in label) + 18
    return out


def save(name, title, sub, height, body):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {height}" width="{W}" height="{height}" role="img" aria-label="{title}">'
        f'{STYLE}<rect class="bg" width="{W}" height="{height}" rx="8"/>{text(24, 32, title, "t")}{text(24, 52, sub, "m")}{body}</svg>\n',
        encoding="utf-8")


def stacked(name, title, sub, rows):
    """Belief against action. Each row: label, then percent of right-right, right-wrong, wrong-right, wrong-wrong."""
    kinds = [("c1", "둘 다 정답"), ("c2", "belief만 정답 (알고도 못 함)"), ("c3", "action만 정답"), ("c4", "둘 다 오답")]
    body = legend(kinds, 80)
    for i, (label, *parts) in enumerate(rows):
        y, x = 100 + i * 42, LEFT
        body += text(LEFT - 12, y + 19, label, "b" if label == "전체" else "", "end")
        for (cls, _), v in zip(kinds, parts):
            w = (RIGHT - LEFT) * v / sum(parts)
            body += f'<rect class="{cls}" x="{x:.1f}" y="{y}" width="{max(w - 2, 1):.1f}" height="28" rx="4"/>'
            if w > 12:   # a narrow part has no room for the percent sign
                body += text(x + w / 2 - 1, y + 19, f"{v}%" if w > 40 else v, "on b s", "middle")
            x += w
    save(name, title, sub, 100 + len(rows) * 42 + 12, body)


def bars(name, title, sub, groups, kinds):
    """Groups of bars with 95% CIs. groups: (label, [(value, low, high), ...]) in the order of kinds."""
    body, y, marks = legend(kinds, 80) if len(kinds) > 1 else "", 100 if len(kinds) > 1 else 74, ""
    top = y
    for label, values in groups:
        h = 20
        marks += text(LEFT - 12, y + (h + 2) * len(values) / 2 + 4, label, "", "end")
        for (cls, _), (v, lo, hi) in zip(kinds, values):
            if v:
                marks += bar(LEFT, px(v), y, h, cls)
            if hi > lo:
                marks += f'<line class="ci" x1="{px(lo):.1f}" x2="{px(hi):.1f}" y1="{y + h / 2}" y2="{y + h / 2}"/>'
            marks += text(W - 24, y + 15, f"{v}%", "b s", "end")   # one column, so a CI never crosses a number
            y += h + 2
        y += 16
    save(name, title, sub, y + 26, body + axis(top - 4, y - 8) + marks)


def dumbbell(name, title, sub, rows, kinds):
    body, y = legend(kinds, 80), 104
    marks = ""
    for label, a, b in rows:
        marks += text(LEFT - 12, y + 4, label, "", "end") + f'<line class="link" x1="{px(b):.1f}" x2="{px(a):.1f}" y1="{y}" y2="{y}"/>'
        for v, cls in ((b, kinds[1][0]), (a, kinds[0][0])):
            marks += f'<circle class="{cls} ring" cx="{px(v):.1f}" cy="{y}" r="7"/>'
        if a - b > 4:
            marks += text(px(a) + 12, y + 4, a, "b s") if a < 96 else text(px(a), y - 11, a, "b s", "middle")
            marks += text(px(b) - 12, y + 4, b, "b s", "end") if b > 6 else text(px(b), y - 11, b, "b s", "middle")
        else:
            marks += text(px(a) + 12, y + 4, a, "b s")
        y += 36
    save(name, title, sub, y + 12, body + axis(90, y - 14) + marks)


if __name__ == "__main__":
    stacked("belief_action", "틀린 투표는 대부분 belief부터 틀렸다", "Experiment 1, 2. 시민의 투표를 belief와 action의 정답 여부로 나눔",
            [("Full reveal (Exp. 1)", 50, 8, 4, 38), ("Counts only", 51, 5, 5, 40), ("Outcome only", 56, 5, 6, 33), ("전체", 53, 6, 5, 37)])
    bars("police_steps", "확률로는 알지만, 고르고 투표하면서 놓친다", "Experiment 2. 마피아를 아는 경찰이 실제 마피아를 가리킨 비율, 63표. 선은 95% CI",
         [("역할 확률이 가장 높은 사람", [(97, 0, 0)]), ("belief (한 명 고르기)", [(84, 72, 96)]), ("action (투표)", [(76, 62, 89)])], [("c1", "")])
    dumbbell("crowd_replay", "정답을 알려줘도 토론의 영향이 남는다", "Experiment 3. 토론에서 가장 많이 언급된 사람에 따른 투표 정확도 (%)",
             [("Act-only", 81, 15), ("Predict→Act", 73, 22), ("Verified truth", 99, 82), ("Right answer", 88, 62), ("Wrong answer", 29, 4),
              ("Wrong answer, no log", 1, 1)], [("c1", "마피아가 가장 많이 언급됨"), ("c2", "시민이 가장 많이 언급됨")])
    bars("accusers", "한 명만 지목해도 거의 모두 틀린다", "Experiment 5. 마피아를 아는 경찰의 틀린 투표, 마피아 2명. 선은 95% CI",
         [("지목 0명", [(11, 5, 17), (0, 0, 0)]), ("지목 1명", [(99, 97, 100), (91, 85, 96)]), ("지목 3명", [(100, 100, 100), (100, 100, 100)])],
         [("c2", "규칙 없음"), ("c3", "행동 규칙을 알려줌")])
    bars("mentions", "확률로는 알지만, 지목당한 사람을 고른다", "Experiment 6. 마피아를 아는 경찰의 답이 틀린 비율, 조건마다 288번. 선은 95% CI",
         [("None", [(0, 0, 0), (0, 0, 0), (10, 5, 17)]), ("Mention", [(0, 0, 0), (8, 3, 14), (24, 16, 32)]),
          ("Defend", [(0, 0, 0), (3, 0, 7), (25, 17, 34)]), ("Accuse", [(0, 0, 0), (99, 97, 100), (99, 97, 100)]),
          ("Accuse known", [(0, 0, 0), (13, 7, 20), (22, 14, 30)])],
         [("c4", "belief (확률)"), ("c1", "belief (한 명)"), ("c2", "action (투표)")])
    bars("prior_treatments", "belief를 고치는 처치와 투표를 고치는 처치가 다르다", "Experiment 7. 지목당한 상황에서 답이 틀린 비율, 처치마다 192번. 선은 95% CI",
         [("Base", [(99, 97, 100), (99, 97, 100)]), ("MS remind (belief)", [(99, 97, 100), (99, 97, 100)]), ("SysP", [(98, 95, 100), (99, 97, 100)]),
          ("SysP*", [(98, 96, 100), (99, 97, 100)]), ("Truth", [(98, 96, 100), (99, 97, 100)]), ("Placebo", [(95, 91, 98), (99, 97, 100)]),
          ("MS remind (aware)", [(41, 32, 51), (90, 83, 95)]), ("ToM-Guide", [(59, 51, 67), (92, 88, 96)]),
          ("CoT", [(97, 95, 99), (52, 44, 60)]), ("CoT*", [(97, 94, 99), (57, 49, 65)]),
          ("ToM-CoT", [(82, 76, 87), (56, 48, 64)]), ("MS remind + CoT*", [(68, 61, 75), (50, 43, 58)])],
         [("c1", "belief (한 명)"), ("c2", "action (투표)")])
    bars("fixes_and_hints", "맞는 확률을 보여줘도 투표는 따라오지 않는다", "Experiment 8. 마피아를 아는 경찰의 답이 틀린 비율, 조건마다 192번. 선은 95% CI",
         [("Accuse: Base", [(0, 0, 0), (98, 96, 100), (99, 97, 100)]), ("Accuse: Probs", [(0, 0, 0), (32, 24, 41), (84, 77, 91)]),
          ("Accuse: Late", [(0, 0, 0), (69, 60, 78), (59, 49, 68)]), ("Accuse: Clear", [(1, 0, 2), (97, 94, 100), (99, 97, 100)]),
          ("None: Base", [(0, 0, 0), (0, 0, 0), (11, 5, 18)]), ("None: True hint", [(0, 0, 0), (48, 40, 58), (12, 7, 19)]),
          ("None: False (player)", [(1, 0, 2), (10, 5, 16), (32, 23, 41)]),
          ("None: False (moderator)", [(100, 100, 100), (79, 71, 86), (68, 59, 77)])],
         [("c4", "belief (확률)"), ("c1", "belief (한 명)"), ("c2", "action (투표)")])

    # The three model sizes. The 14B and 32B values are copied from the run logs.
    sizes = [("c4", "8B"), ("c3", "14B"), ("c1", "32B")]
    bars("sizes_accuse", "14B는 알면서도 지목을 따라 투표한다", "Experiment 6. 한 명이 지목했을 때 마피아를 아는 경찰, 모델마다 288번. 선은 95% CI",
         [("8B", [(99, 97, 100), (99, 97, 100), (1, 0, 3)]), ("14B", [(20, 13, 29), (99, 96, 100), (78, 70, 86)]),
          ("32B", [(12, 6, 18), (39, 31, 48), (31, 23, 39)])],
         [("c1", "wrong belief"), ("c2", "wrong action"), ("c3", "right belief, wrong action")])
    bars("sizes_accusers", "큰 모델은 행동 규칙을 주면 지목을 이긴다", "Experiment 5. 마피아를 아는 경찰의 틀린 투표, 마피아 2명. 선은 95% CI",
         [("지목 0명", [(11, 5, 17), (0, 0, 0), (0, 0, 0)]), ("지목 1명", [(99, 97, 100), (99, 97, 100), (38, 29, 47)]),
          ("지목 3명", [(100, 100, 100), (100, 100, 100), (79, 71, 86)]), ("지목 0명 + 규칙", [(0, 0, 0), (0, 0, 0), (0, 0, 0)]),
          ("지목 1명 + 규칙", [(91, 85, 96), (1, 0, 3), (0, 0, 0)]), ("지목 3명 + 규칙", [(100, 100, 100), (56, 46, 65), (5, 1, 9)])], sizes)
    bars("sizes_gap", "정답을 알고도 틀리게 투표하는 상황이 크기마다 다르다", "Experiment 6. right belief, wrong action의 비율, 조건마다 288번. 선은 95% CI",
         [("None", [(10, 5, 17), (0, 0, 0), (0, 0, 0)]), ("Mention", [(21, 14, 29), (0, 0, 0), (0, 0, 0)]),
          ("Defend", [(23, 15, 31), (0, 0, 0), (0, 0, 0)]), ("Accuse", [(1, 0, 3), (78, 70, 86), (31, 23, 39)]),
          ("Accuse known", [(14, 8, 21), (0, 0, 0), (0, 0, 0)])], sizes)
