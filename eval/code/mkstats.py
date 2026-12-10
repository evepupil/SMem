import json,os,re,statistics,importlib.util
spec=importlib.util.spec_from_file_location("g","$HOME/bench/grade_v5.py")
g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
key=json.load(open("/root/bench-secret/ANSWERS_SECRET.json"))
qs={q["id"]:q for q in json.load(open("/home/agent/bench/questions.json"))}
H=["claude","codex","dsh"]; C=["smem","none"]
def load(h,c): return [json.loads(l) for l in open("results5/%s_%s.jsonl"%(h,c))]
def wr(k,n):
    if n==0: return [0,0]
    p=k/n; z=1.96; d=1+z*z/n; c=(p+z*z/(2*n))/d
    m=z*((p*(1-p)/n+z*z/(4*n*n))**0.5)/d
    return [round(100*max(0,c-m),1),round(100*min(1,c+m),1)]
empty=set()
base="/home/agent/bench/thin"
for d in os.listdir(base):
    p=os.path.join(base,d)
    if not os.path.isdir(p): continue
    n=0
    for root,dirs,files in os.walk(p):
        if ".git" in dirs: dirs.remove(".git")
        n+=len(files)
    if n==0: empty.add(d)
NONINF={"approver","oncall","cadence","freeze","tracker","mirror","doclang","uilang","uiverify","adr"}
out={"meta":{"questions":len(qs),"repos":len(set(v["repo"] for v in qs.values())),"empty_repos":len(empty),
             "arms":{"smem":"with SMem memory","none":"no memory"}},
     "arms":{},"category":{},"inferability":{},"repo_content":{},"failure_modes":{}}
for c in C:
    for h in H:
        rs=load(h,c); n=len(rs)
        ok=[r for r in rs if r["rc"]==0]
        k=sum(1 for r in rs if r["rc"]==0 and g.grade(r["answer"],key[r["fid"]]["answer"]))
        lat=[r["lat"] for r in rs]; lok=[r["lat"] for r in ok]
        out["arms"]["%s_%s"%(h,c)]={"n":n,"valid":len(ok),"correct":k,
            "acc":round(100*k/n,1),"ci":wr(k,n),
            "acc_valid":round(100*k/max(1,len(ok)),1),
            "lat_median_all":round(statistics.median(lat),1),
            "lat_median_valid":round(statistics.median(lok),1) if lok else None,
            "lat_mean_all":round(statistics.mean(lat),1),"timeouts":n-len(ok)}
cats=sorted(set(q["cat"] for q in qs.values()))
for cat in cats:
    row={}
    for h in H:
        r={}
        for c in C:
            rs=[x for x in load(h,c) if x["cat"]==cat]
            k=sum(1 for x in rs if x["rc"]==0 and g.grade(x["answer"],key[x["fid"]]["answer"]))
            r[c]=[k,len(rs)]
        row[h]=r
    out["category"][cat]=row
for label,f in [("non_inferable",lambda x:x["cat"] in NONINF),("inferable",lambda x:x["cat"] not in NONINF),
                ("empty_repo",lambda x:x["repo"] in empty),("has_source",lambda x:x["repo"] not in empty)]:
    out["inferability"][label]={}
    for h in H:
        for c in C:
            rs=[x for x in load(h,c) if f(x)]
            k=sum(1 for x in rs if x["rc"]==0 and g.grade(x["answer"],key[x["fid"]]["answer"]))
            out["inferability"][label]["%s_%s"%(h,c)]={"k":k,"n":len(rs),"acc":round(100*k/max(1,len(rs)),1)}
# failure taxonomy for smem arms
for h in H:
    tax={"prior_override":0,"hedged":0,"extraction_bug":0,"other":0}
    for r in load(h,"smem"):
        if r["rc"]!=0 or g.grade(r["answer"],key[r["fid"]]["answer"]): continue
        a=g.clean(r["answer"]); et=set(g.toks(g.clean(key[r["fid"]]["answer"])))
        if a in ("```","","`"): tax["extraction_bug"]+=1
        elif et<=set(g.toks(a)): tax["hedged"]+=1
        elif any(w in a for w in ("memory","note","stale","caveat")): tax["hedged"]+=1
        else: tax["prior_override"]+=1
    out["failure_modes"][h]=tax
json.dump(out,open("$HOME/smem-eval-data/stats.json","w"),indent=1)
print(json.dumps({k:out["arms"][k] for k in out["arms"]},indent=0)[:300])
print("stats.json written")
