"""Read one pinned external XMILE source, not a general importer."""
import hashlib,json,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
REV="21aab02739dc5187bc9564e4d3de14e575905d2f"
BLOB="f61ec1e4e3ab8d3b5fad3e9c8c570567cf5659c4"
URL=f"https://raw.githubusercontent.com/SDXorg/test-models/{REV}/samples/teacup/teacup.xmile"
def run():
    with urllib.request.urlopen(URL,timeout=30) as r: raw=r.read(65537)
    if hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()!=BLOB:
        raise ValueError("external source git blob mismatch")
    root=ET.fromstring(raw)
    ns={"x":"http://docs.oasis-open.org/xmile/ns/XMILE/v1.0"}
    vs=root.find("x:model/x:variables",ns)
    items={v.attrib["name"]:dict(role=v.tag.split("}")[-1],equation=v.findtext("x:eqn",namespaces=ns),
             outflows=[f.text.strip('"') for f in v.findall("x:outflow",ns)]) for v in vs}
    flow=items["Heat Loss to Room"];stock=items["Teacup Temperature"]
    assert flow["equation"]=='("Teacup Temperature"-"Room Temperature")/"Characteristic Time"'
    assert stock["outflows"]==["Heat Loss to Room"]
    assert float(items["Characteristic Time"]["equation"])>0
    result=dict(source=URL,revision=REV,git_blob=BLOB,sha256=hashlib.sha256(raw).hexdigest(),
                license="MIT repository; James Houghton, teacup XMILE; external audit only",
                variables=items,edges=[
                    ["Teacup Temperature","Heat Loss to Room","+"],
                    ["Room Temperature","Heat Loss to Room","-"],
                    ["Characteristic Time","Heat Loss to Room","unknown"],
                    ["Heat Loss to Room","Teacup Temperature","-"]],
                sign_scope="positive characteristic time; last edge is outflow effect on stock accumulation; time derivative sign is conditional on temperature gap",
                note="not imported into generated corpus; no simulator run or dynamic equivalence claim")
    out=Path("artifacts/e4-external");out.mkdir(parents=True,exist_ok=True)
    (out/"teacup.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result,indent=2))
if __name__=="__main__":run()
