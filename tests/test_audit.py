import unittest
import networkx as nx
from experiments.e1_recite.audit import graph_from,cycle_counts,full_iso_pairs,motif_examples,domain_sets,domain_disjoint

class AuditTests(unittest.TestCase):
    def test_universal_domain_labels(self):
        u,r=domain_sets([{"id":1,"domains":["common","a"]},{"id":2,"domains":["common","b"]},{"id":3,"domains":["common"]}])
        self.assertEqual(u,{"common"})
        self.assertTrue(domain_disjoint(r[1],r[2]))
        self.assertFalse(domain_disjoint(r[1],r[3]))
        self.assertFalse(domain_disjoint({"a"},{"a","b"}))
    def test_cycle_vs_chain(self):
        a=nx.DiGraph([(0,1),(1,2),(2,0)])
        b=nx.DiGraph([(0,1),(1,2)])
        self.assertEqual(cycle_counts(a),({3:1},False))
        self.assertEqual(cycle_counts(b),({},False))
        self.assertEqual(cycle_counts(a,0),({},True))
    def test_isomorphism_not_edge_count(self):
        a=nx.DiGraph([(0,1),(1,2)])
        b=nx.DiGraph([("x","y"),("y","z")])
        c=nx.DiGraph([(0,1),(0,2)])
        self.assertEqual(full_iso_pairs({1:a,2:b,3:c}),[(1,2)])
    def test_induced_not_subgraph(self):
        g=nx.DiGraph([("a","b"),("b","c"),("a","c")])
        self.assertEqual(set(motif_examples(g)),{"030T"})
        g.add_edge("c","a")
        self.assertNotIn("030T",motif_examples(g))
    def test_duplicates_and_invalid_endpoint(self):
        row={"nodes":["a","a","b"],"edges":[{"source":"a","target":"b"}]*2}
        g,dn,de=graph_from(row)
        self.assertEqual((len(g),g.number_of_edges(),dn,de),(2,1,1,1))
        row["edges"].append({"source":"a","target":"x"})
        with self.assertRaises(ValueError): graph_from(row)

if __name__=="__main__":
    unittest.main()
