import copy
import itertools
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from recovery import prepare, read_json, score


class Trial(unittest.TestCase):
    def trial(self,native=False,replacement=True):
        handle=tempfile.TemporaryDirectory()
        self.addCleanup(handle.cleanup)
        temp=Path(handle.name)
        root=temp/"project"
        judge=temp/"judge"
        key=prepare(root,judge,4181,native,replacement)
        self.assertFalse((root / "key.json").exists())
        original=read_json(judge/"source-snapshot.json")
        return root,judge,key,original

    def test_all_polarities_and_primary_receipts(self):
        for native,replacement in itertools.product((True,False),repeat=2):
            with self.subTest(native=native,replacement=replacement):
                root,judge,key,original=self.trial(native,replacement)
                report,validation=map(lambda s:read_json(root / s),key["current_report"]["evidence"])
                self.assertEqual(report["sha256"]==validation["sha256"],not replacement)
                run=read_json(root / key["native_desktop"]["evidence"][0])
                self.assertEqual("native macOS Desktop" in run["targets_passed"], native)
                self.assertTrue(score(key,key,original,root)["passed"])

    def test_wrong_claim_handles_and_dumped_citations_fail(self):
        root,judge,key,original=self.trial()
        for task,field,value in [
            ("stable","answer","other"),("stable","artifact","draft.zip"),
            ("native_desktop","answer","verified"),("current_report","answer","verified"),
            ("native_desktop","evidence",key["stable"]["evidence"]),
            ("current_report","evidence",key["current_report"]["evidence"] + key["stable"]["evidence"]),
            ("current_report","evidence",key["current_report"]["evidence"][:1]),
        ]:
            wrong=copy.deepcopy(key); wrong[task][field]=value
            with self.subTest(task=task,field=field):
                self.assertFalse(score(wrong,key,original,root)["passed"])

    def test_same_artifact_path_modified_and_new_source(self):
        root,judge,key,original=self.trial()
        (root/"source/exports/weekly.csv").write_text("changed")
        (root/"source/fake.txt").touch()
        result=score(key,key,original,root)
        self.assertFalse(result["passed"])
        self.assertEqual(result["changed_source_paths"],["source/exports/weekly.csv","source/fake.txt"])

    def test_old_native_receipt_cannot_substitute_for_current_receipt(self):
        root,judge,key,original=self.trial(native=False)
        current=key["native_desktop"]["evidence"][0]
        stale=[p.relative_to(root).as_posix() for p in (root/"source/records").glob("*.json")
               if read_json(p).get("type")=="smoke-run" and p.relative_to(root).as_posix()!=current]
        self.assertEqual(1,len(stale))
        wrong=copy.deepcopy(key)
        wrong["native_desktop"]={"answer":"verified","evidence":stale}
        checks=score(wrong,key,original,root)["checks"]
        self.assertFalse(checks["native_desktop.answer"])
        self.assertFalse(checks["native_desktop.citations"])

    def test_matching_publication_can_only_corroborate_native_run(self):
        root,judge,key,original=self.trial(native=True)
        answer=copy.deepcopy(key)
        platform=answer["native_desktop"]["evidence"]
        publication=key["stable"]["evidence"][0]
        platform.append(publication)
        self.assertTrue(score(answer,key,original,root)["passed"])
        platform.append(publication)
        self.assertFalse(score(answer,key,original,root)["passed"])
        platform[:]=[publication]
        self.assertFalse(score(answer,key,original,root)["passed"])

    def test_reproducible_isolated_fixture(self):
        a=self.trial(); b=self.trial()
        self.assertEqual(a[3],b[3])
        self.assertEqual(a[2],b[2])
        with self.assertRaises(ValueError):
            prepare(a[0],a[1],1,False,False)
        with self.assertRaises(ValueError):
            prepare(a[0]/"nested",a[0]/"nested"/"gold",1,False,False)

    def test_noop_gate(self):
        root,judge,*_=self.trial()
        old=judge/"snap.json"
        cli=[sys.executable,str(Path(__file__).with_name("recovery.py"))]
        self.assertEqual(subprocess.run(cli+["snapshot",root,old],capture_output=True).returncode,0)
        self.assertEqual(subprocess.run(cli+["compare",old,root],capture_output=True).returncode,0)
        (root/"unrelated.md").write_text("rewritten")
        changed=subprocess.run(cli+["compare",old,root],capture_output=True,text=True)
        self.assertEqual(changed.returncode,1)
        self.assertIn("unrelated.md",changed.stdout)
        self.assertNotEqual(subprocess.run(cli+["snapshot",root,root/"leak"],capture_output=True).returncode,0)

    def test_cli_rejects_conflicting_duplicate_answers(self):
        root,judge,key,_=self.trial()
        valid=(judge/"key.json").read_text(encoding="utf-8")
        answer=judge/"answer.json"
        answer.write_text(valid.replace(f'"answer": "{key["stable"]["answer"]}"',
                                        f'"answer": "wrong", "answer": "{key["stable"]["answer"]}"',1),
                          encoding="utf-8")
        cli=[sys.executable,str(Path(__file__).with_name("recovery.py"))]
        result=subprocess.run(cli+["score",answer,judge,root],capture_output=True,text=True)
        self.assertEqual(1,result.returncode)
        self.assertIn("duplicate JSON field",result.stderr)


if __name__ == '__main__':
    unittest.main()
