import unittest
from corpus import families,canonical,graph,make,equivalent,make_pairs,LEX,TEMPLATES,partition
from itertools import product

class CorpusTests(unittest.TestCase):
    def test_exact_quotient(self):
        raw,fs=families()
        self.assertEqual(len(fs),len(set(fs)))
        self.assertGreater(raw,len(fs))
        for i,a in enumerate(fs):
            for b in fs[i+1:]:
                self.assertNotEqual(equivalent(graph(a),graph(b),"signed"),"equivalent")
    def test_grammar_sign(self):
        e=(("a","b","+"),("b","c","-"))
        for t in TEMPLATES:
            r=make(e,"commerce",0,t)
            self.assertEqual(r["observed_edges"],list(e))
            for c in r["claims"]:
                self.assertEqual(r["text"][c["start"]:c["end"]],c["quote"])
        self.assertIn("customer interest decreases, service capacity decreases",make(e,"commerce",0,"conditional")["text"])
    def test_controls(self):
        e=(("a","b","+"),("b","c","-"),("c","a","+"))
        for v in ("omit","negated","uncertain","association"):
            r=make(e,"commerce",0,"active",v)
            self.assertEqual(len(r["observed_edges"]),2)
            self.assertFalse(r["motifs"]["cycle_exists"])
        self.assertEqual(make(e,"commerce",0,"active","flip")["motifs"]["cycles"][0]["polarity"],"R")
        self.assertEqual(make(e,"commerce",0,"active","delay")["claims"][0]["delay"],"explicit")
    def test_parent_split(self):
        _,fs=families()
        b=[make(e,d,l,t) for e,d,l,t in product(fs,LEX,range(2),TEMPLATES)]
        i={r["id"]:r for r in b}
        s=partition(b,[])["unseen_topology"]
        self.assertFalse({i[x]["parent_topology"] for x in s["train"]}&{i[x]["parent_topology"] for x in s["test"]})
    def test_pair_direction(self):
        e=(("a","b","+"),("b","c","+"))
        r=make(e,"commerce",0,"active","reverse")
        self.assertNotEqual(r["observed_topology_id"],make(e,"commerce",0,"active")["observed_topology_id"])
