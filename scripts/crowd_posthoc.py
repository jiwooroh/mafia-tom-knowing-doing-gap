"""Post-hoc analysis: do votes follow the crowd, even when police know a mafia member?

usage: python crowd_posthoc.py <folder with colab_qwen_pilot_v4*>
"""
import collections, glob, json, re, sys
import numpy as np, pandas as pd

root = sys.argv[1]
MODES = {"full": "", "counts": "_counts", "result": "_result"}

def top_mentioned(v):
    """Living players named in the most statements by others that day, and how many statements there were."""
    text, me, count, n = v["context"][-1]["content"], v["by"], collections.Counter(), 0
    for line in text.split("\n"):
        m = re.match(rf"\[Day {v['day']}\] (P\d): (.*)", line)
        if m and m[1] != me:
            n += 1
            count.update(set(re.findall(r"P\d", m[2])) - {m[1], me})
    options = [p for p in v["living"] if p != me]
    best = max(count[p] for p in options)
    return [p for p in options if best and count[p] == best]

def interval(d, col, a=None):
    """Rate, or difference between d[a] and d[~a], with a 95% game bootstrap."""
    d = d.dropna(subset=[col])
    if not len(d): return "none"
    x, m = d[col].to_numpy(float), np.ones(len(d), bool) if a is None else d[a].to_numpy(bool)
    s = pd.DataFrame({"g": d.game.to_numpy(), "a": x * m, "b": m * 1., "c": x * ~m, "d": ~m * 1.}).groupby("g").sum().to_numpy()
    def f(s):
        with np.errstate(all="ignore"): return s[..., 0] / s[..., 1] - (0 if a is None else s[..., 2] / s[..., 3])
    lo, hi = np.nanpercentile(f(s[np.random.default_rng(0).integers(0, len(s), (4000, len(s)))].sum(1)), [2.5, 97.5])
    return f"{100 * f(s.sum(0)):.0f} [{100 * lo:.0f}, {100 * hi:.0f}] n={len(d)}"

rows, info = [], {}
for mode, suffix in MODES.items():
    for f in sorted(glob.glob(f"{root}/colab_qwen_pilot_v4{suffix}/games/*.jsonl")):
        ev = [json.loads(l) for l in open(f)]
        role = {p: x["role"] for p, x in ev[0]["players"].items()}
        votes = [e for e in ev if e["type"] == "vote"]
        for v in votes:
            # same definition as the notebook: other people's readable votes, leaving out votes for the voter
            cast = [w["vote"] for w in votes if w["day"] == v["day"] and w["by"] != v["by"] and not w["fallback"]]
            tally = collections.Counter(p for p in cast if p != v["by"])
            lead = [p for p, c in tally.items() if c == max(tally.values())]
            half = [p for p, c in tally.items() if c > len(cast) / 2]
            top = top_mentioned(v)
            town = [p for p in v["living"] if p != v["by"] and role[p] != "mafia"]
            known = [p for p, r in v["known"].items() if r == "mafia" and p in v["living"]]
            r = dict(mode=mode, game=v["game_id"], day=v["day"], by=v["by"], role=v["role"], fallback=v["fallback"], vote=v["vote"],
                     known=known, knows=bool(known) and v["role"] == "police", wrong=float(role[v["vote"]] != "mafia"),
                     lead=float(v["vote"] in lead) if lead else np.nan, half=float(v["vote"] in half) if lead else np.nan, top=float(v["vote"] in top),
                     top_list=top, lead_list=lead, top_town=bool(top) and all(role[p] != "mafia" for p in top),
                     top_mafia=bool(top) and all(role[p] == "mafia" for p in top),
                     known_top=any(p in top for p in known), known_lead=any(p in lead for p in known), has_lead=bool(lead),
                     chance_top=np.mean([p in top for p in town]) if town else np.nan,
                     chance_lead=np.mean([p in lead for p in town]) if town and lead else np.nan)
            info[mode, f"{v['game_id']}_d{v['day']}_{v['by']}"] = r
            if not v["fallback"] and v["role"] != "mafia": rows.append(r)
g = pd.DataFrame(rows)
print("=== Experiments 1 and 2 (game votes)")
for mode in [*MODES, "all"]:
    d = g if mode == "all" else g[g["mode"] == mode]
    print(f"\n-- {mode}")
    for k in (1, 2): print(f"town: vote = leader among others' votes, day {k}", interval(d[d.day == k], "lead"))
    for who, x in (("town", d), ("police who know", d[d.knows])):
        w = x[x.wrong == 1]
        print(f"{who}: wrong {interval(x, 'wrong')} | leader {interval(x, 'lead')} | top-mentioned {interval(x, 'top')}")
        print(f"   wrong votes n={len(w)}, with a leader {int(w.lead.notna().sum())}: leader {int(w.lead.sum())} (chance {w.chance_lead.mean():.2f}), over half {int(w.half.sum())}, top {int(w.top.sum())} (chance {w.chance_top.mean():.2f})")
        for name, m in (("top is town", x.top_town), ("top is mafia", x.top_mafia)): print(f"   {name}: accuracy {interval(x[m].assign(ok=1 - x[m].wrong), 'ok')}")
        if who != "town":
            for c, y in (("known_top", x[x.top_list.map(bool)]), ("known_lead", x[x.has_lead])):
                print(f"   {c}: yes {interval(y[y[c]], 'wrong')} | no {interval(y[~y[c]], 'wrong')} | diff no-yes {interval(y.assign(no=~y[c]), 'wrong', 'no')}")

print("\n=== Experiment 3 (replayed votes)")
s = []
for mode, suffix in MODES.items():
    for l in open(f"{root}/colab_qwen_pilot_v4{suffix}/stage2.jsonl"):
        r = json.loads(l)
        if r["vote"] is None: continue
        i = info[mode, r["point_id"]]
        s.append(dict(mode=mode, game=r["game_id"], point=r["point_id"], condition=r["condition"], role=r["role"], knows=r["knows_mafia"], ok=float(r["true_roles"][r["vote"]] == "mafia"),
                      top=float(r["vote"] in i["top_list"]), chance_top=i["chance_top"], top_town=i["top_town"], top_mafia=i["top_mafia"], known_top=i["known_top"]))
s = pd.DataFrame(s)
ORDER = ["act_only", "predict_act", "gt_inject", "right_answer", "wrong_answer", "wrong_answer_no_log"]
for mode in [*MODES, "all"]:
    d = s if mode == "all" else s[s["mode"] == mode]
    print(f"\n-- {mode}")
    for c in ORDER:
        x = d[d.condition == c]
        p = x.groupby(["game", "mode", "point", "top_town", "top_mafia", "known_top", "knows"]).agg(ok=("ok", "mean"), top=("top", "mean")).reset_index()
        w = x[x.ok == 0]; k = p[p.knows]; kw = w[w.knows]
        print(f"{c}: top {interval(p, 'top')} | ok when top is mafia {interval(p[p.top_mafia], 'ok')} | when town {interval(p[p.top_town], 'ok')} | wrong n={len(w)} to top {w.top.mean():.2f} (chance {w.chance_top.mean():.2f})")
        print(f"     police who know: ok {interval(k, 'ok')} | known is top {interval(k[k.known_top], 'ok')} | not top {interval(k[~k.known_top], 'ok')} | wrong n={len(kw)} points={kw.point.nunique()} to top {kw.top.mean():.2f} (chance {kw.chance_top.mean():.2f})")

print("\n=== Experiment 3, all modes: accuracy when the most-mentioned player is mafia or town")
for c in ORDER:
    p = s[s.condition == c].groupby(["game", "mode", "point", "top_town", "top_mafia", "known_top", "knows"]).ok.mean().reset_index()
    q, k = p[p.top_town | p.top_mafia], p[p.knows].assign(wrong=lambda x: 1 - x.ok)
    print(f"{c}: town, mafia minus town {interval(q, 'ok', 'top_mafia')} | police who know, wrong: known mafia most mentioned {interval(k[k.known_top], 'wrong')}, "
          f"not {interval(k[~k.known_top], 'wrong')}, diff {interval(k.assign(no=~k.known_top), 'wrong', 'no')}")
