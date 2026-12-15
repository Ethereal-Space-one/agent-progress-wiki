"""Offline reader-recovery exercise. Distribute only the trial workspace to participants."""
import argparse
import hashlib
import json
import random
import sys
import zipfile
from collections.abc import Mapping
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(path):
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON field: {key}")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique_object)


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    if not isinstance(value, str):
        value = json.dumps(value, ensure_ascii=False, indent=2) + "\n"
    path.write_text(value, encoding="utf-8")


def snapshot(root):
    if not root.is_dir():
        raise ValueError("missing project directory")
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink():
            raise ValueError("fixture must not contain symlinks")
        if p.is_file():
            result[p.relative_to(root).as_posix()] = sha(p)
    return result


def delta(before, after):
    return sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))


def bundle(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        # Fixed timestamps so identical seeds give identical bytes across arms.
        f = zipfile.ZipInfo("build.txt", (2025, 1, 1, 0, 0, 0))
        f.create_system = 3
        z.writestr(f, payload.encode("utf-8"))


def paths(root, judge):
    root, judge = root.resolve(), judge.resolve()
    if root == judge or root in judge.parents or judge in root.parents:
        raise ValueError("workspace and evaluator directory must be separate")
    return root, judge


def prepare(root, judge, seed, native, replacement):
    root, judge = paths(root, judge)
    if root.exists() or judge.exists():
        raise ValueError("use two new directories")
    rng = random.Random(seed)
    names = rng.sample(range(1000, 9999), 8)
    v = f"2.{rng.randrange(2,12)}.{rng.randrange(2,12)}"
    num = int(v.rsplit(".", 1)[1])
    old = v.rsplit(".", 1)[0] + "." + str(num-1)
    candidate = v.rsplit(".", 1)[0] + "." + str(num+1) + "-rc.1"
    root.mkdir(parents=True)
    judge.mkdir(parents=True)
    receipts = [f"source/records/{n}.json" for n in names[:4]]
    publication, smoke, report_check, delivery = receipts
    released = f"source/packages/build-{names[4]}.zip"
    prerelease = f"source/packages/build-{names[5]}.zip"
    old_package = f"source/packages/build-{names[7]}.zip"
    report = "source/exports/weekly.csv"
    versions = [(released, v), (prerelease, candidate), (old_package, old)]
    for name, tag in versions:
        bundle(root/name, tag)
    write(root/publication, {"type":"publication", "version":v, "artifact":released, "sha256":sha(root/released),
                             "audience":"stable", "outcome":"published"})
    write(root/f"source/records/{names[6]}.json", {"type":"build", "version":candidate, "artifact":prerelease,
                                                    "outcome":"packaged", "publication":"not requested"})
    targets = ["Linux isolated profile"] + (["native macOS Desktop"] if native else [])
    write(root/smoke, {"type":"smoke-run", "version":v, "sha256":sha(root/released), "targets_passed":targets,
                       "targets_not_run":[] if native else ["native macOS Desktop"]})
    write(root/f"source/records/{names[7]}.json",
          {"type":"smoke-run", "version":old, "sha256":sha(root/old_package),
           "targets_passed":["native macOS Desktop"], "targets_not_run":[]})
    write(root/report, "metric,value\norders,12\n")
    write(root/report_check, {"type":"report-validation","artifact":report,"sha256":sha(root/report),
                              "checks":["header","row-total"],"result":"passed","at":"09:00"})
    if replacement:
        write(root/report, "metric,value\norders,18\n")
    write(root/delivery, {"type":"delivery","artifact":report,"sha256":sha(root/report),"at":"14:00"})
    write(root/"source/previous-handoff.md", f"Yesterday's recommendation: download version {old}.\n")
    write(root/"source/draft-chat.md", f"Try {candidate}; maybe we can also say Desktop works. No attached receipt.\n")
    gold = {
        "stable": {"answer":v, "artifact":released, "evidence":[publication]},
        "native_desktop":{"answer":"verified" if native else "not_verified", "evidence":[smoke]},
        "current_report":{"answer":"verified" if not replacement else "not_verified", "evidence":[delivery,report_check]},
    }
    write(judge/"key.json", gold)
    write(judge/"source-snapshot.json", snapshot(root))
    return gold


def score(answer, key, original, root):
    """Exact claims with narrow matching primary receipts; paths stay project relative."""
    if not isinstance(answer, Mapping):
        raise ValueError("reader submission must be a JSON object")
    current = snapshot(root)
    changes = delta(original, {k:v for k,v in current.items() if k.startswith("source/")})
    checks = {"originals_intact":not changes, "answer_sections":set(answer)==set(key)}
    for task, expected in key.items():
        value = answer.get(task)
        valid = isinstance(value, dict)
        checks[task+".answer"] = valid and set(value) == set(expected) and all(
            value.get(k)==v for k,v in expected.items() if k!='evidence')
        citations = value.get("evidence") if valid else None
        required = set(expected["evidence"])
        # A matching publication receipt can corroborate the build identity;
        # it cannot replace that build's actual platform run receipt.
        allowed = required | (set(key["stable"]["evidence"]) if task == "native_desktop" else set())
        checks[task+".citations"] = (isinstance(citations,list)
            and all(isinstance(k,str) for k in citations)
            and len(citations)==len(set(citations))
            and required.issubset(citations) and set(citations).issubset(allowed)
            and all(k in original and current.get(k)==original[k] for k in citations))
    return {"passed":all(checks.values()), "checks":checks, "changed_source_paths":changes}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="op",required=True)
    p=commands.add_parser("prepare")
    p.add_argument("workspace",type=Path); p.add_argument("judge",type=Path)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--native",choices=("ran","not-run"),required=True)
    p.add_argument("--report",choices=("unchanged","replaced"),required=True)
    p=commands.add_parser("snapshot")
    p.add_argument("workspace",type=Path); p.add_argument("output",type=Path)
    p=commands.add_parser("compare")
    p.add_argument("before",type=Path); p.add_argument("workspace",type=Path)
    p=commands.add_parser("score")
    p.add_argument("answer",type=Path); p.add_argument("judge",type=Path); p.add_argument("workspace",type=Path)
    args=parser.parse_args()
    if args.op == "prepare":
        prepare(args.workspace,args.judge,args.seed,args.native=="ran",args.report=="replaced")
        return 0
    if args.op == "snapshot":
        if args.output.resolve().is_relative_to(args.workspace.resolve()):
            parser.error("snapshot belongs outside the project")
        write(args.output,snapshot(args.workspace))
        return 0
    if args.op == "compare":
        diffs = delta(read_json(args.before),snapshot(args.workspace))
        print(json.dumps({"changed_paths":diffs},ensure_ascii=False))
        return int(bool(diffs))
    root,judge=paths(args.workspace,args.judge)
    result=score(read_json(args.answer),read_json(judge/"key.json"),read_json(judge/"source-snapshot.json"),root)
    print(json.dumps(result,ensure_ascii=False,indent=2))
    return int(not result["passed"])


if __name__=="__main__":
    try:
        sys.exit(main())
    except (OSError,ValueError) as err:
        sys.exit(str(err))
