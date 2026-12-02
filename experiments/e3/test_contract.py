import unittest
import hashlib
import networkx as nx
from contract import Evidence,Claim,project,equivalent,motifs

TEXT="A raises B. B raises C. C lowers A. A does not affect B."
def c(a,b,status,sign,quote,context="m",attribution="author",delay="unknown"):
    start=TEXT.index(quote)
    return Claim(a,b,status,sign,context,attribution,Evidence("d",hashlib.sha256(TEXT.encode()).hexdigest(),start,start+len(quote),quote),delay)
def graph(edges):
    g=nx.DiGraph()
    g.add_nodes_from("ABC")
    for a,b,s in edges:g.add_edge(a,b,sign=s)
    return g
def p(cs):
    return project(dict.fromkeys("ABC","unknown"),cs,{"d":TEXT},context="m",attribution="author")

class ContractTests(unittest.TestCase):
    def test_renaming(self):
        g=graph([("A","B","+"),("B","C","-")])
        h=nx.relabel_nodes(g,{"A":"z","B":"x","C":"y"})
        self.assertEqual(equivalent(g,h,"signed"),"equivalent")
    def test_direction_change(self):
        a=graph([("A","B","+"),("B","C","+")])
        b=graph([("A","B","+"),("C","B","+")])
        self.assertEqual(equivalent(a,b),"different")
    def test_single_edge_reversal_is_isomorphic(self):
        self.assertEqual(equivalent(graph([("A","B","+")]),graph([("B","A","+")]),"signed"),"equivalent")
    def test_sign_flip(self):
        a=graph([("A","B","+"),("B","C","+"),("C","A","+")])
        b=graph([("A","B","+"),("B","C","+"),("C","A","-")])
        self.assertEqual(equivalent(a,b),"equivalent")
        self.assertEqual(equivalent(a,b,"signed"),"different")
        self.assertEqual(motifs(a)["cycles"][0]["polarity"],"R")
        self.assertEqual(motifs(b)["cycles"][0]["polarity"],"B")
    def test_unknown(self):
        a=graph([("A","B","unknown"),("B","C","+"),("C","A","+")])
        b=graph([("A","B","+"),("B","C","+"),("C","A","+")])
        self.assertEqual(equivalent(a,b,"signed"),"unresolved")
        self.assertEqual(motifs(a)["cycles"][0]["polarity"],"unknown")
    def test_incomplete_text(self):
        g,_=p([c("A","B","asserted","+","A raises B."),c("B","C","asserted","+","B raises C.")])
        self.assertFalse(motifs(g)["cycle_exists"])
        self.assertEqual(motifs(g)["triads"][0]["kind"],"chain")
    def test_negation_is_not_negative_sign(self):
        g,u=p([c("A","B","negated","unknown","A does not affect B.")])
        self.assertEqual(g.number_of_edges(),0)
        self.assertIn(("A","B"),u)
        with self.assertRaises(ValueError):p([c("A","B","negated","-","A does not affect B.")])
    def test_association_not_causal(self):
        g,u=p([c("A","B","association","unknown","A raises B.")])
        self.assertEqual(g.number_of_edges(),0)
    def test_uncertainty_not_assertion(self):
        g,u=p([c("A","B","uncertain","unknown","A raises B.")])
        self.assertEqual(g.number_of_edges(),0)
    def test_contradiction(self):
        g,u=p([c("A","B","asserted","+","A raises B."),c("A","B","negated","unknown","A does not affect B.")])
        self.assertFalse(g.has_edge("A","B"))
        self.assertEqual(u["A","B"],["asserted","negated"])
    def test_no_cross_context_or_speaker_cycle(self):
        g,_=p([c("A","B","asserted","+","A raises B."),c("B","C","asserted","+","B raises C.",context="other"),c("C","A","asserted","-","C lowers A.",attribution="critic")])
        self.assertEqual(g.number_of_edges(),1)
    def test_offsets(self):
        bad=Claim("A","B","asserted","+","m","author",Evidence("d",hashlib.sha256(TEXT.encode()).hexdigest(),0,2,"fake"))
        with self.assertRaises(ValueError):p([bad])
    def test_induced_vs_cycle(self):
        g=graph([("A","B","+"),("B","C","+"),("C","A","+"),("A","C","+")])
        self.assertEqual(motifs(g)["triads"],[])
        self.assertTrue(any(len(x["nodes"])==3 for x in motifs(g)["cycles"]))
    def test_long_cycle(self):
        g=nx.DiGraph((i,(i+1)%6) for i in range(6))
        out=motifs(g,max_cycle_length=5)
        self.assertTrue(out["cycle_exists"])
        self.assertEqual(out["cycles"],[])
    def test_cycle_cap(self):
        g=graph([("A","B","+"),("B","A","+"),("B","C","+"),("C","B","+")])
        self.assertTrue(motifs(g,cycle_cap=1)["truncated"])
    def test_coexisting_cycles(self):
        g=graph([("A","B","+"),("B","A","+"),("B","C","-"),("C","B","+")])
        self.assertEqual({x["polarity"] for x in motifs(g)["cycles"]},{"R","B"})
    def test_typed_unknown(self):
        g=graph([("A","B","+")])
        self.assertEqual(equivalent(g,g,"typed"),"unresolved")
    def test_sign_conflict(self):
        g,_=p([c("A","B","asserted","+","A raises B."),c("A","B","asserted","-","A raises B.")])
        self.assertTrue(g["A"]["B"]["sign_conflict"])
        self.assertEqual(g["A"]["B"]["sign"],"unknown")

if __name__=="__main__":
    unittest.main()
