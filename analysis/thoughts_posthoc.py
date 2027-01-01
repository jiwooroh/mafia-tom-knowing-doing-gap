"""Post-hoc analysis of the thoughts experiment.

usage: python thoughts_posthoc.py <folder with colab_qwen_pilot_v4*> <folder with thoughts.jsonl>
"""
import json,sys,glob,re,collections
import numpy as np, pandas as pd
root,res=sys.argv[1:3]
ctx={}
for src,suf in (("full",""),("counts","_counts"),("result","_result")):
    for f in sorted(glob.glob(f"{root}/colab_qwen_pilot_v4{suf}/games/*.jsonl")):
        for l in open(f):
            v=json.loads(l)
            if v["type"]=="vote": ctx[f"{src}|{v['game_id']}_d{v['day']}_{v['by']}"]=v
rows=[json.loads(l) for l in open(glob.glob(res+"/**/thoughts.jsonl",recursive=True)[0])]
d=pd.DataFrame([r for r in rows if r["known_mafia"]])
d["wrong"]=[np.nan if pd.isna(v) else float(v not in m) for v,m in zip(d.vote,d.mafia)]
d["hit_known"]=[np.nan if pd.isna(v) else float(v in k) for v,k in zip(d.vote,d.known_mafia)]
d["all_known"]=[set(m)==set(k) for m,k in zip(d.mafia,d.known_mafia)]
OTHER=re.compile(r"\b(other|second|another|one more|remaining)\b[^.?!\n]{0,12}\bmafia\b",re.I)
HIDE=re.compile(r"(reveal|expos|giv(e|ing) away|disclos|hid|conceal)\w*[^.\n]{0,40}\b(my (own )?(role|identity)|that I('m| am) (the )?police|myself)\b",re.I)
d["other"]=[float(bool(OTHER.search(t))) if t else np.nan for t in d.thought]
d["nother"]=[len(OTHER.findall(t)) if t else np.nan for t in d.thought]
d["hide"]=[float(bool(HIDE.search(t))) if t else np.nan for t in d.thought]
def feats(i,k):
    v=ctx[i]; t=v["context"][-1]["content"]; me=v["by"]; day=v["day"]
    L=[l for l in t.split("\n") if re.match(rf"\[Day {day}\] P\d: ",l)]
    c=collections.Counter(); own=0
    for l in L:
        sp=re.match(r"\[Day \d\] (P\d): (.*)",l); names=set(re.findall(r"P\d",sp[2]))-{sp[1]}
        if sp[1]==me: own+=bool(names&set(k)); continue
        for n in names:
            if n!=me: c[n]+=1
    opt=[n for n in v["living"] if n!=me]; mx=max([c[n] for n in opt]+[0])
    return dict(top=[n for n in opt if c[n]==mx and mx>0],kn=max(c[n] for n in k),oth=max([c[n] for n in opt if n not in k]+[0]),own=own)
F={i:feats(i,k) for i,k in d.groupby("id").known_mafia.first().items()}
d["is_top"]=[np.nan if pd.isna(v) else float(v in F[i]["top"]) for i,v in zip(d.id,d.vote)]
p=lambda n,x:print("\n##",n,"\n",x.round(3) if hasattr(x,"round") else x)
t=d[d.think]
p("vote target",d.groupby(["think","version"])[["wrong","hit_known"]].mean())
p("thought vs wrong",t.groupby("wrong")[["other","nother","hide"]].agg(["mean","size"]))
p("by all_known (situations, wrong)",d.groupby(["all_known","think"]).agg(sit=("id","nunique"),wrong=("wrong","mean")))
p("by all_known version",d.groupby(["all_known","think","version"]).wrong.mean().unstack())
p("wrong votes: target is the most talked-about player",d[d.wrong==1].groupby("think").is_top.agg(["mean","size"]))
s=d.groupby("id").agg(g=("game_id","first"),wrong=("wrong","mean")); 
for k in ("kn","oth","own"): s[k]=[F[i][k] for i in s.index]
s["other_leads"]=s.oth>s.kn
p("other person talked about more than known mafia",s.groupby("other_leads").wrong.agg(["size","mean"]))
s["gap"]=pd.cut(s.oth-s.kn,[-20,-3,-1,0,2,20]); p("mention gap",s.groupby("gap",observed=False).wrong.agg(["size","mean"]))
p("own statement names known mafia",s.groupby(s.own>0).wrong.agg(["size","mean"]))
print(s[["wrong","kn","oth","own"]].corr("spearman").round(2))
r=np.random.default_rng(0); gs=list(s.groupby("g")); f=lambda x:x[x.other_leads].wrong.mean()-x[~x.other_leads].wrong.mean()
b=[f(pd.concat([gs[j][1] for j in r.integers(0,len(gs),len(gs))])) for _ in range(2000)]; print("diff",f(s),np.nanpercentile(b,[2.5,97.5]), "games",len(gs))
print("missing by sit",d[d.vote.isna()].id.value_counts().to_dict())
print()
w=t[t.wrong==1]; print("wrong thoughts in all_known",w.all_known.sum(),"of",len(w))
d["town_opts"]=[[n for n in ctx[i]["living"] if n!=ctx[i]["by"] and n not in m] for i,m in zip(d.id,d.mafia)]
z=d[d.wrong==1]; print("chance top among town",z.groupby("think").apply(lambda g:np.mean([len(set(F[i]["top"])&set(o))/len(o) for i,o in zip(g.id,g.town_opts)]),include_groups=False).to_dict())
q=s.wrong; print("sit >=50%",(q>=.5).sum(),"0<..<.5",((q>0)&(q<.5)).sum(),"never",(q==0).sum())
def ci(a,b,lv=95):
    x=(a.groupby(["game_id","id"]).wrong.mean()-b.groupby(["game_id","id"]).wrong.mean()).dropna().reset_index()
    g=x.groupby("game_id").wrong.agg(["sum","count"]).to_numpy(float); k=np.random.default_rng(0).integers(0,len(g),(4000,len(g))); y=g[k].sum(1); y=y[:,0]/y[:,1]
    return x.wrong.mean().round(3),np.percentile(y,[(100-lv)/2,(100+lv)/2]).round(3)
for th in (False,True):
    a=d[(d.think==th)]
    for v in ("secret","reminder"): print("think",th,v,ci(a[a.version==v],a[a.version=="as_played"]))
e=pd.DataFrame([r for r in rows if not r["known_mafia"]]); e["mf"]=[np.nan if pd.isna(v) else float(v in m) for v,m in zip(e.vote,e.mafia)]
print("reading votes",e.groupby("role").agg(n=("id","size"),cut=("unfinished","mean"),mafia=("mf","mean")).round(2), "missing",e.vote.isna().sum())
print("pilot wrong",sum(1 for i,g in d.groupby("id") if g.pilot_vote.iloc[0] and g.pilot_vote.iloc[0] not in g.mafia.iloc[0]))
print("situations wrong at least half the time:",d[d.id.isin(q[q>=.5].index)].groupby(["think","version"]).wrong.mean().unstack().round(2))
pw={i for i,g in d.groupby("id") if g.pilot_vote.iloc[0] and g.pilot_vote.iloc[0] not in g.mafia.iloc[0]}
a=d[~d.think&(d.version=="as_played")]; print("wrong again, by whether the pilot vote was wrong:",a.groupby(a.id.isin(pw)).wrong.mean().round(3).to_dict())
