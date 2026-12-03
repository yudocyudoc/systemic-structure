"""M3.2 public SDX audit: recorded trajectory agreement, not structural equivalence."""
import argparse, csv, hashlib, json, re, subprocess, sys, tempfile, shutil, warnings
from pathlib import Path
REV="21aab02739dc5187bc9564e4d3de14e575905d2f"
EXT={".mdl",".xmile",".stmx"}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(s):return re.sub(r"[\s_]+"," ",str(s).strip().casefold())
def clean(s):return " ".join(str(s).split())
def simulate(path,ref):
    import numpy as np,pandas as pd,pysd,ast
    p=Path(path);rp=Path(ref)
    df=pd.read_csv(rp,sep="\t" if rp.suffix==".tab" else ",",encoding="utf-8-sig")
    ts=pd.to_numeric(df.iloc[:,0],errors="raise").to_numpy(float)
    assert len(ts)>1 and np.isfinite(ts).all() and (np.diff(ts)>0).all()
    assert len(ts)<=50000
    with tempfile.TemporaryDirectory() as td:
        local=Path(td)/p.name;shutil.copy2(p,local)
        with warnings.catch_warnings(record=True) as w:
            m=(pysd.read_vensim if p.suffix.lower()==".mdl" else pysd.read_xmile)(str(local))
            # use all native output variables; compare all reference columns, no subset chosen by fit
            y=m.run(flatten_output=True)
        yi=np.asarray(y.index,float);assert len(yi)>1 and (np.diff(yi)>0).all()
        right=np.clip(np.searchsorted(yi,ts),1,len(yi)-1);left=right-1
        ix=np.where(abs(yi[left]-ts)<=abs(yi[right]-ts),left,right)
        tol=np.minimum(np.min(np.diff(yi))/4,5e-6*np.maximum(1,abs(ts)))
        assert len(np.unique(ix))==len(ts) and np.all(abs(yi[ix]-ts)<=tol), "canonical times do not map uniquely to native grid"
        y=y.iloc[ix]
        snapped=int(np.count_nonzero(abs(yi[ix]-ts)>1e-8));filled=[]
        cols={norm(c):c for c in y.columns};assert len(cols)==len(y.columns)
        compared=[];missing=[];errors=[]
        for c in df.columns[1:]:
            if norm(c) not in cols:missing.append(str(c));continue
            a=pd.to_numeric(df[c],errors="raise").to_numpy(float);b=np.asarray(y[cols[norm(c)]],float)
            if not np.isfinite(b).all():raise ValueError("nonfinite simulation")
            if not np.isfinite(a).all():
                finite=np.isfinite(a)
                if finite.any() and np.isnan(a[~finite]).all() and np.all(a[finite]==a[finite][0]) and np.allclose(b,b[0],rtol=1e-10,atol=1e-10):
                    a[~finite]=a[finite][0];filled.append(str(c));df[c]=a
                else:raise ValueError("missing dynamic or nonfinite reference")
            # Canonical outputs can be rounded; fixed tolerance before runs.
            scale=max(float(np.max(np.abs(a))),1.)
            err=float(np.max(np.abs(a-b))/scale)
            compared.append(str(c));errors.append(err)
        passed=bool(compared) and not missing and max(errors)<=.001
        if not passed:return dict(ok=False,compared=len(compared),missing=missing,max_error=max(errors,default=None),reason="reference mismatch")
        docs=m.doc
        descriptions=[]
        for _,r in docs.iterrows():
            name=str(r.get("Real Name",""));comment=str(r.get("Comment",""));unit=str(r.get("Unit",""))
            if comment.strip() and comment.lower()!="nan":descriptions.append(clean(name+": "+comment+" ["+unit+"]"))
        # AST of translator output, never label a graph from text.
        gen=local.with_suffix(".py")
        tree=ast.parse(gen.read_text(encoding="utf-8"))
        blocks=[]
        for node in tree.body:
            if isinstance(node,(ast.FunctionDef,ast.Assign)):
                for child in ast.walk(node):
                    if isinstance(child,(ast.FunctionDef,ast.ClassDef)) and child.body and isinstance(child.body[0],ast.Expr) and isinstance(child.body[0].value,ast.Constant) and isinstance(child.body[0].value.value,str):
                        child.body.pop(0)
                blocks.append(ast.unparse(node))
        code="\n".join(blocks);assert code.strip()
        # deterministic 9 samples per reference column, keep physical magnitudes and actual times.
        ix=np.unique(np.linspace(0,len(ts)-1,9).round().astype(int))
        trace="time "+", ".join(f"{ts[i]:.6g}" for i in ix)+"\n"
        for c in compared:
            trace+=c+": "+", ".join(f"{float(df[c].iloc[i]):.6g}" for i in ix)+"\n"
        return dict(ok=True,compared=len(compared),missing=[],max_error=max(errors),rows=len(ts),snapped=snapped,filled_constant_columns=filled,warnings=[str(x.message)[:200] for x in w][:8],code=code,descriptions=descriptions,trace=trace)
def main(root,out):
    assert subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()==REV
    assert not subprocess.check_output(["git","-C",str(root),"status","--porcelain"],text=True).strip()
    lic=root/"LICENSE";assert lic.is_file()
    groups=[]
    # Entire samples inventory; tests only if a README, canonical data and provenance are present.
    for base in ("samples","tests"):
        for d in sorted({p.parent for p in (root/base).rglob("*") if p.suffix.lower() in EXT and p.is_file()}):
            files=sorted(p for p in d.iterdir() if p.is_file() and p.suffix.lower() in EXT)
            rd=next((p for p in d.iterdir() if p.name.lower()=="readme.md"),None)
            refs=[p for p in d.iterdir() if p.name.lower() in ("output.csv","output.tab")]
            desc=rd.read_text(errors="replace") if rd else ""
            # Conservative provenance screen; no rights adjudication from absence alone.
            provenance=bool(re.search(r"(?i)contributions|author",desc))
            warning=bool(re.search(r"(?i)all rights reserved|permission required|non.?commercial|copyright",desc))
            g=dict(id=d.relative_to(root).as_posix(),kind=base,readme=rd.relative_to(root).as_posix() if rd else None,provenance=provenance,rights_flag=warning,files=[dict(path=p.relative_to(root).as_posix(),sha=sha(p)) for p in files],references=[dict(path=p.relative_to(root).as_posix(),sha=sha(p)) for p in refs],results=[])
            # First pilot: all eligible complete samples, no arbitrary test selection.
            selected_tests={"delay_fixed","delays","smooth","active_initial","chained_initialization","comparisons","constant_expressions","control_vars","eval_order","if_then_else","integ","lookup","lookups","pulse","ramp","step","time","trend","initial","logical","min_max","forecast","delay_pipeline","delay_xmile","exponential","logarithms","arithmetics","arguments","builtin_max","builtin_min"}
            if (base!="samples" and d.name not in selected_tests) or not provenance or warning or len(refs)!=1:
                g["status"]="quarantine";groups.append(g);continue
            # Only native .mdl/.xmile/.stmx translated, separate child with bounded execution.
            for p in files:
                try:
                    r=subprocess.run([sys.executable,__file__,"--one",str(p),str(refs[0])],capture_output=True,text=True,timeout=30)
                    if r.returncode:raise RuntimeError(r.stderr[-500:])
                    z=json.loads(r.stdout.split("M3_RESULT ",1)[1])
                except Exception as e:z=dict(ok=False,reason=str(e)[:500])
                z.update(path=p.relative_to(root).as_posix(),format=p.suffix.lower());g["results"].append(z)
            g["status"]="eligible" if any(z["ok"] for z in g["results"]) else "quarantine"
            # Keep only descriptive paragraph before contribution table, no contacts.
            g["description"]=clean(re.split(r"(?im)^Contributions\s*$",desc)[0])
            groups.append(g)
    result=dict(revision=REV,license_sha256=sha(lic),groups=groups)
    out.write_text(json.dumps(result,indent=2))
    print("M3_SUMMARY",json.dumps([dict(id=g["id"],status=g["status"],results=[{k:v for k,v in z.items() if k not in ("code","descriptions","trace")} for z in g["results"]]) for g in groups if g["kind"]=="samples"]))
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--one":
        z=simulate(*sys.argv[2:]);print("M3_RESULT "+json.dumps(z))
    else:
        p=argparse.ArgumentParser();p.add_argument("--root",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();main(a.root,a.out)
