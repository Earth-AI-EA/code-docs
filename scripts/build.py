"""Check project.json against the code and write one self-contained HTML file."""
import argparse
import json
import sys
from pathlib import Path

from scan import mask, scan

HERE = Path(__file__).resolve().parent


def mask_values(value):
    if isinstance(value, str):
        return mask(value)
    if isinstance(value, list):
        return [mask_values(v) for v in value]
    if isinstance(value, dict):
        return {k: mask_values(v) for k, v in value.items()}
    return value


def check(project, files):
    problems = []
    diagrams = project.get("diagrams", {})
    top = project.get("top")
    if top not in diagrams:
        problems.append("'top' does not name a diagram")
    reached = {top}
    for did, d in diagrams.items():
        nodes = d.get("nodes", [])
        ids = [n.get("id") for n in nodes]
        if not nodes:
            problems.append("%s: no nodes" % did)
        if len(ids) != len(set(ids)):
            problems.append("%s: repeated node id" % did)
        edges = d.get("edges", [])
        for e in edges:
            for end in ("from", "to"):
                if e.get(end) not in ids:
                    problems.append("%s: arrow %s '%s' is not a node" % (did, end, e.get(end)))
        has_in = {e.get("to") for e in edges}
        has_out = {e.get("from") for e in edges}
        for i, n in enumerate(nodes):
            where = "%s/%s" % (did, n.get("id"))
            if i and n.get("id") not in has_in:
                problems.append(where + ": nothing leads here")
            if n.get("id") not in has_out and not n.get("final") and n.get("shape") != "end":
                problems.append(where + ": no way out (add an arrow, or \"final\": true)")
            if n.get("shape") == "decision" and sum(e.get("from") == n.get("id") for e in edges) < 2:
                problems.append(where + ": a decision needs two or more arrows out")
            child = n.get("child")
            if child:
                reached.add(child)
                if child not in diagrams:
                    problems.append(where + ": child '%s' does not exist" % child)
            code = n.get("code")
            if not code:
                if not n.get("no_code"):
                    problems.append(where + ": needs 'code' or 'no_code'")
                continue
            text = files.get(code.get("file"))
            if text is None:
                problems.append(where + ": file '%s' not found" % code.get("file"))
                continue
            for number, line in enumerate(text.split("\n"), 1):
                if code.get("find") and code["find"] in line:
                    code["line"] = number
                    break
            else:
                problems.append(where + ": '%s' not found in %s" % (code.get("find"), code.get("file")))
    for did in diagrams:
        if did not in reached:
            problems.append("%s: no block opens this diagram" % did)
    return problems


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("folder")
    ap.add_argument("-o", "--output", default="document.html")
    ap.add_argument("--allow-problems", action="store_true")
    args = ap.parse_args()

    project = json.loads(Path(args.project).read_text(encoding="utf-8-sig"))
    files, _ = scan(args.folder)
    problems = check(project, files)
    for p in problems:
        print("PROBLEM", p)
    if problems and not args.allow_problems:
        sys.exit("%d problem(s). Nothing written." % len(problems))

    data = {"project": mask_values(project), "files": files, "problems": problems}
    blob = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    template = (HERE.parent / "engine" / "template.html").read_text(encoding="utf-8")
    Path(args.output).write_text(template.replace("/*DATA*/null", blob), encoding="utf-8")
    print("wrote", args.output, "(%d diagrams, %d files)" % (len(project["diagrams"]), len(files)))


if __name__ == "__main__":
    main()
