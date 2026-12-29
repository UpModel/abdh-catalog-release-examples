from pathlib import Path
import tempfile
import unittest
import check_report as check

HERE=Path(__file__).resolve().parent
class GateTest(unittest.TestCase):
    def setUp(self):
        self.good=check.load(HERE/"clean-dataset.json")
        self.status=check.load(HERE/"clean-status.json")
    def route(self,status=None,dataset=None,run="SUCCEEDED"):
        r=check.evaluate(run,self.status if status is None else status,self.good if dataset is None else dataset)
        self.assertFalse(r["releaseAuthorized"])
        return r["route"]
    def test_pass(self): self.assertEqual(self.route(),"PASS_TO_NEXT_LOCAL_CHECK")
    def test_block(self): self.assertEqual(self.route(check.load(HERE/"demo-status.json"),check.load(HERE/"demo-dataset.json")),"HOLD")
    def test_run_failed(self): self.assertEqual(self.route(run="FAILED"),"HOLD")
    def test_run_running(self): self.assertEqual(self.route(run="RUNNING"),"HOLD")
    def test_invalid_status(self): self.assertEqual(self.route({"status":"PAYMENT_LIMIT","releaseDecision":"PASS"}),"HOLD")
    def test_empty(self): self.assertEqual(self.route(dataset=[]),"HOLD")
    def test_multiple(self): self.assertEqual(self.route(dataset=self.good*2),"HOLD")
    def test_version(self):
        self.good[0]["version"]="2.0.0"; self.assertEqual(self.route(),"HOLD")
    def test_ruleset(self):
        self.good[0]["ruleset"]="unknown"; self.assertEqual(self.route(),"HOLD")
    def test_source(self):
        self.good[0]["source"]="https://example.com"; self.assertEqual(self.route(),"HOLD")
    def test_status_mismatch(self):
        self.status["releaseDecision"]="REVIEW"; self.assertEqual(self.route(),"HOLD")
    def test_false_pass(self):
        self.good[0]["summary"]["errors"]=1; self.assertEqual(self.route(),"HOLD")
    def test_missing_findings(self):
        del self.good[0]["findings"]; self.assertEqual(self.route(),"HOLD")
    def test_boolean_count(self):
        self.good[0]["summary"]["warnings"]=False; self.assertEqual(self.route(),"HOLD")
    def test_review(self):
        self.status["releaseDecision"]="REVIEW"; self.good[0]["status"]="REVIEW"; self.assertEqual(self.route(),"HOLD")
    def test_empty_input(self):
        self.good[0]["input"]["rows"]=0; self.assertEqual(self.route(),"HOLD")
    def test_invalid_json(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.json"
            for value in ('{"status":"COMPLETED","status":"INVALID_INPUT"}','{"value":NaN}'):
                p.write_text(value)
                with self.assertRaises(ValueError): check.load(p)
    def test_oversized(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"big.json"; p.write_bytes(b" "* (check.MAX_BYTES+1))
            with self.assertRaises(ValueError): check.load(p)
if __name__=="__main__": unittest.main()
