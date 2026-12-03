"""M3 source adapter. Lexical Modelica views, not an elaborator/simulator.
No private source required by audit mode. Never infer causal signs from connect().
"""
import argparse, collections, hashlib, html, json, re, subprocess
from html.parser import HTMLParser
from pathlib import Path

BSL = "608cf499af56233766130afe2cfa0a7b80d5cc6d"
SDX = "21aab02739dc5187bc9564e4d3de14e575905d2f"
FAMILIES = ("InformationProcessing","Policy","Blocks","Incubators","Transceivers","Actuators")
HELD = "Transceivers"
TOK = re.compile(r'"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|//[^\n]*|/\*.*?\*/|[A-Za-z_]\w*|[^\s]', re.S)
class Text(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in ("script","style"): self.skip+=1
        if tag in ("p","li","br","div","tr"): self.parts.append(" ")
    def handle_endtag(self,tag):
        if tag in ("script","style"): self.skip=max(0,self.skip-1)
        self.parts.append(" ")
    def handle_data(self,data):
        if not self.skip:self.parts.append(data)
def clean(s): return " ".join(s.split())
def prose(s):
    p=Text();p.feed(s.replace(r'\"','"').replace(r'\n',' '));return clean(html.unescape(" ".join(p.parts)))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def revision(root,expected):
    actual=subprocess.check_output(["git","-C",str(root),"rev-parse","HEAD"],text=True).strip()
    if actual!=expected:raise ValueError((root,actual,expected))
    # Fail closed on local edits including new untracked source.
    if subprocess.check_output(["git","-C",str(root),"status","--porcelain"],text=True).strip():raise ValueError("Dirty upstream checkout")
def ordered(p):return [s.strip() for s in p.read_text().splitlines() if s.strip()]
def remove_annotations(s):
    tokens=[m for m in TOK.finditer(s) if not m[0].startswith(("//","/*"))]
    ranges=[];i=0
    while i<len(tokens):
        if tokens[i][0]=="annotation" and i+1<len(tokens) and tokens[i+1][0]=="(":
            j=i+1;depth=0
            while j<len(tokens):
                if tokens[j][0]=="(":depth+=1
                elif tokens[j][0]==")":depth-=1
                if not depth:break
                j+=1
            if j==len(tokens):raise ValueError("Unbalanced annotation")
            ranges.append((tokens[i].start(),tokens[j].end()));i=j+1
        else:i+=1
    for a,b in reversed(ranges):s=s[:a]+" "+s[b:]
    return s
def extract(p,root,family,kind):
    raw=p.read_text(encoding="utf-8-sig");name=p.stem
    stripped=remove_annotations(raw)
    header=re.search(r"\b(?:block|model)\s+"+re.escape(name)+r'\b\s*("(?:\\.|[^"\\])*")?',stripped,re.S)
    if not header:raise ValueError(("missing class",p))
    if not re.search(r"\bend\s+"+re.escape(name)+r"\s*;",stripped):raise ValueError(("missing end",p))
    doc=prose(" ".join(m.group(1)[1:-1] for m in re.finditer(r'Documentation\s*\(\s*info\s*=\s*("(?:\\.|[^"\\])*")',raw,re.S)))
    title=prose(header.group(1)[1:-1]) if header.group(1) else ""
    strings=[];out=[];last=0
    for m in TOK.finditer(stripped):
        t=m[0]
        if t.startswith('"') or t.startswith(("//","/*")):
            strings.append(t[1:-1] if t.startswith('"') else t.lstrip("/").rstrip("*/"));out.append(stripped[last:m.start()]);out.append(" ");last=m.end()
    out.append(stripped[last:]);code="".join(out)
    code=re.sub(r"(?m)^\s*within\s+[^;]*;","",code)
    code=re.sub(r"\b"+re.escape(name)+r"\b","CLASS_SELF",code)
    # Declaration strings removed: lexical view, NOT executable Modelica.
    connections=[clean(x) for x in re.findall(r"\bconnect\s*\([^;]+?\)\s*;",code,re.S)]
    code=clean(code);descriptions=list(dict.fromkeys(t for t in (clean(title+" "+doc),prose(" ".join(strings))) if t))
    structures=list(dict.fromkeys(t for t in (code,clean(" ".join(connections))) if t))
    assert descriptions and structures,(p,descriptions)
    return dict(id=f"{family}.{name}",name=name,family=family,kind=kind,path=p.relative_to(root).as_posix(),sha256=sha(p),description_views=descriptions,structure_views=structures,code=code,connect_count=len(connections),documentation=bool(doc))
def inventory(root):
    revision(root,BSL);base=root/"BusinessSimulation"
    assert (root/"LICENSE.md").is_file()
    assert tuple(ordered(base/"MoleculesOfStructure/package.order"))==FAMILIES
    molecules=[]
    for family in FAMILIES:
        d=base/"MoleculesOfStructure"/family
        for name in ordered(d/"package.order"):
            molecules.append(extract(d/(name+".mo"),root,family,"molecule"))
    examples=[extract(base/"Examples"/(name+".mo"),root,"Examples","example") for name in ordered(base/"Examples/package.order")]
    assert len(molecules)==23 and len(examples)==12
    assert len({m["id"] for m in molecules})==23
    # Use explicit type declarations in examples as presence evidence, not inferred labels.
    instances=[]
    known={m["id"] for m in molecules}
    pattern=r"\b(?:BusinessSimulation\.)?MoleculesOfStructure\.(\w+)\.(\w+)\s+(\w+)\b([^;]*);"
    for e in examples:
        for m in re.finditer(pattern,e["code"]):
            target=m[1]+"."+m[2]
            if target not in known:continue
            instance=m[3]
            links=[x for x in re.findall(r"\bconnect\s*\([^;]+?\)\s*;",e["code"]) if re.search(r"\b"+re.escape(instance)+r"\s*(?:\.|\[)",x)]
            context=clean(" ".join([instance+m[4],*links]))
            # mask target class token if it occurs elsewhere in local context
            context=re.sub(r"\b"+re.escape(m[2])+r"\b","TARGET_TYPE",context)
            instances.append(dict(example=e["id"],target=target,instance=instance,query=context,connections=len(links)))
    return dict(revision=BSL,license_file_sha256=sha(root/"LICENSE.md"),molecules=molecules,examples=examples,instances=instances)
def audit(data):
    mol=data["molecules"];ex=data["examples"]
    return dict(revision=data["revision"],license_file_sha256=data["license_file_sha256"],molecules=len(mol),examples=len(ex),families=dict(collections.Counter(x["family"] for x in mol)),train=sum(x["family"]!=HELD for x in mol),heldout=sum(x["family"]==HELD for x in mol),description_views=sum(len(x["description_views"]) for x in mol),structure_views=sum(len(x["structure_views"]) for x in mol),molecule_connect_statements=sum(x["connect_count"] for x in mol),example_connect_statements=sum(x["connect_count"] for x in ex),documented=sum(x["documentation"] for x in mol),explicit_instances=len(data["instances"]),instance_target_counts=dict(collections.Counter(x["target"] for x in data["instances"])),files=[{k:x[k] for k in ("id","path","sha256","connect_count","documentation")} for x in mol+ex])
def sdx_audit(root):
    revision(root,SDX)
    counts={}
    for part in ("tests","samples"):
        d=root/part;assert d.is_dir()
        files=[p for p in d.rglob("*") if p.is_file()]
        models=[p for p in files if p.suffix.lower() in {".mdl",".xmile",".stmx",".itmx",".mo",".vpm"}]
        groups=sorted({p.parent.relative_to(root).as_posix() for p in models})
        outputs=[p for p in files if p.name.lower() in {"output.csv","output.tab"}]
        counts[part]=dict(model_files=len(models),extensions=dict(collections.Counter(p.suffix.lower() for p in models)),model_directories=len(groups),canonical_outputs=len(outputs),directories=groups)
    return dict(revision=SDX,license_file_sha256=sha(root/"LICENSE"),inventory=counts,training_status="quarantine: directory grouping and per-model rights not adjudicated")
def test():
    s='model T "annotation(x)" // annotation(a)\n Real x annotation(Placement(origin={1,2})); equation x=1; annotation(Documentation(info="<p>nested )</p>")); end T;'
    r=remove_annotations(s)
    assert '"annotation(x)"' in r and "Placement" not in r and "nested" not in r and "x=1" in r
    assert prose("<p>one &amp; two</p>")=="one & two"
    try:remove_annotations("annotation((x)")
    except ValueError:pass
    else:raise AssertionError("unbalanced")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--bsl",type=Path,required=True);p.add_argument("--sdx",type=Path);p.add_argument("--out",type=Path,required=True);p.add_argument("--private-views",type=Path);a=p.parse_args();test()
    data=inventory(a.bsl);result={"bsl":audit(data)}
    if a.sdx:result["sdx"]=sdx_audit(a.sdx)
    a.out.write_text(json.dumps(result,indent=2))
    if a.private_views:a.private_views.write_text(json.dumps(data,indent=2))
    print(json.dumps({**result["bsl"],"files":"see audit JSON"},indent=2))
