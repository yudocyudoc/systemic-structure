import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"experiments/e1_recite"))
from text_audit import mentions,retrieve,concentration

class TextAuditTests(unittest.TestCase):
    def test_word_boundaries(self):
        self.assertEqual(mentions("stock livestock STOCK","stock"),[(0,5),(16,21)])
    def test_whitespace(self):
        self.assertEqual(mentions("fishing\n effort","fishing effort"),[(0,15)])
    def test_comention_does_not_label(self):
        a=retrieve("Demand does not affect price.","Demand","price")
        self.assertEqual(a["joint_sentences"],1)
        self.assertEqual(a["claim_status"],"UNREVIEWED")
        self.assertEqual(a["influence_sign"],"UNKNOWN")
        for w in a["windows"]:
            self.assertEqual(w["text"],"Demand does not affect price."[w["start"]:w["end"]])
    def test_different_sentences(self):
        a=retrieve("Demand rose. Price fell.","Demand","Price")
        self.assertEqual(a["joint_sentences"],0)
        self.assertEqual(len(a["windows"]),2)
    def test_partner_concentration(self):
        t=[dict(anchor={"id":i},positive={"id":99},negative={"id":98}) for i in range(5)]
        self.assertEqual(concentration(t)["positive"]["top1_share"],1)
