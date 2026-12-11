"""Rebuild profile/README.md: the org's repos grouped by semester tag (e.g. semester-2-2025-2026), newest first.

Usage: python build_index.py [ORG]      (needs the gh CLI, logged in)
       python build_index.py --test
"""
import json, re, subprocess, sys
from pathlib import Path

ORG = "miyxotkem-uit"
TAG = re.compile(r"^semester-([12])-(\d{4})-(\d{4})$")


def render(repos):
    groups = {}
    for r in repos:
        tags = [m for t in r["topics"] if (m := TAG.match(t))]
        key = (int(tags[0][2]), int(tags[0][1])) if tags else None  # (start year, term)
        groups.setdefault(key, []).append(r)
    out = ["# UIT projects", "", "My course projects at UIT, newest semester first.", ""]
    for key in sorted((k for k in groups if k), reverse=True) + ([None] if None in groups else []):
        out.append(f"## Semester {key[1]}, {key[0]}-{key[0] + 1}" if key else "## No semester tag")
        out.append("")
        for r in sorted(groups[key], key=lambda r: r["name"]):
            desc = f" — {r['description']}" if r["description"] else ""
            out.append(f"- [{r['name']}]({r['url']}){desc}")
        out.append("")
    return "\n".join(out)


def fetch(org):
    raw = subprocess.run(
        ["gh", "api", "--paginate", f"orgs/{org}/repos?per_page=100"],
        check=True, capture_output=True, text=True, encoding="utf-8",
    ).stdout
    repos = json.loads(raw.replace("][", ","))  # --paginate concatenates JSON arrays
    return [
        {"name": r["name"], "url": r["html_url"], "description": r["description"], "topics": r.get("topics", [])}
        for r in repos if r["name"] != ".github"
    ]


def test():
    r = lambda n, *t: {"name": n, "url": f"u/{n}", "description": None, "topics": list(t)}
    md = render([r("A", "semester-1-2025-2026"), r("B", "semester-2-2025-2026"), r("C", "semester-1-2026-2027"), r("D")])
    order = [md.index(s) for s in ("Semester 1, 2026-2027", "Semester 2, 2025-2026", "Semester 1, 2025-2026", "No semester tag")]
    assert order == sorted(order), md
    print("ok")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        test()
    else:
        out = Path(__file__).parent / "profile" / "README.md"
        out.parent.mkdir(exist_ok=True)
        out.write_text(render(fetch(sys.argv[1] if len(sys.argv) > 1 else ORG)), encoding="utf-8")
        print(f"wrote {out}")
