"""Rebuild the upload zips in downloads/ from the skill folders.

  python build_downloads.py

Each zip holds the files git tracks in that skill's folder (plus new files not yet committed), under one top
folder with the skill's name. Folder entries are left out, so the zip's entry count is its file count.
claude.ai takes at most 200 files per skill: the script stops if a skill goes over.
"""
import json
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.abspath(__file__))
SKILLS = ["deck-builder", "presentation-slides", "presentation-charts", "research-report-builder", "research-storm"]
LIMIT = 200
FORM = re.compile(r"/library/templates/([^/]+)/build\.py$")
SKIP = ("__pycache__", ".pyc", ".DS_Store", "Thumbs.db")


TEXT = (".md", ".py", ".json", ".txt", ".ps1", ".js", ".html", ".css", ".csv", ".yml", ".yaml", ".svg")


def read(path):
    """File bytes as the repo stores them: a Windows checkout turns LF into CRLF, so text goes back to LF."""
    data = open(path, "rb").read()
    return data.replace(b"\r\n", b"\n") if path.lower().endswith(TEXT) else data


def files(skill):
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", skill], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.splitlines()
    return sorted(f for f in out if not any(s in f for s in SKIP) and os.path.isfile(os.path.join(ROOT, f)))


def main():
    os.makedirs(os.path.join(ROOT, "downloads"), exist_ok=True)
    bad = []
    # presentation-slides also works when it is installed alone: it carries a copy of the chart rules its checker reads
    rules = read(os.path.join(ROOT, "presentation-charts", "scripts", "gen", "chart_style.py"))
    with open(os.path.join(ROOT, "presentation-slides", "tool", "vendor", "chart_style.py"), "wb") as f:
        f.write(rules)
    for skill in SKILLS:
        fs = files(skill)
        forms = {}
        if skill == "presentation-slides":           # one script per form is more than 200 files: the zip holds them all in
            own = [f for f in fs if FORM.search(f)]  # library/templates/forms.json, and fill.py takes a form out when it is used
            forms = {FORM.search(f).group(1): read(os.path.join(ROOT, f)).decode("utf-8") for f in own}
            fs = [f for f in fs if f not in own]
        out = os.path.join(ROOT, "downloads", skill + ".zip")
        if len(fs) > LIMIT:
            # a skill whose folder is larger than the limit ships a packed zip (pictures joined into sheets and
            # similar); keep that zip's layout and only refresh the entries whose file changed in the folder
            if not os.path.isfile(out):
                bad.append(f"{skill}: {len(fs)} files, over the {LIMIT} file limit, and no packed zip to refresh")
                continue
            # the packed copies of some files differ from the folder on purpose, so only files changed since the
            # last commit are carried into the zip
            # DL_BASE: compare with an older commit when the changes are already committed (default: HEAD)
            base = os.environ.get("DL_BASE", "HEAD")
            touched = set(subprocess.run(["git", "diff", "--name-only", base, "--", skill], cwd=ROOT,
                                         capture_output=True, text=True, check=True).stdout.split())
            subprocess.run(["git", "checkout", "HEAD", "--", f"downloads/{skill}.zip"], cwd=ROOT, check=True)
            old = zipfile.ZipFile(out)
            names = [n for n in old.namelist() if not n.endswith("/")]
            tmp = out + ".new"
            changed = 0
            with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
                for n in names:
                    src = os.path.join(ROOT, *n.split("/"))
                    data = old.read(n)
                    if n in touched and os.path.isfile(src):
                        new = read(src)
                        if new != data:
                            changed += 1
                            data = new
                    z.writestr(n, data)
                # files added since the base commit are not in the packed zip yet: add them
                for n in sorted(touched - set(names)):
                    src = os.path.join(ROOT, *n.split("/"))
                    if os.path.isfile(src):
                        z.writestr(n, read(src))
                        names.append(n)
                        changed += 1
            old.close()
            os.replace(tmp, out)
            if len(names) > LIMIT:
                bad.append(f"{skill}: packed zip has {len(names)} files")
            print(f"{skill}.zip: packed, {len(names)} files, {changed} refreshed from the folder")
            continue
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for f in fs:
                z.writestr(f.replace("\\", "/"), read(os.path.join(ROOT, f)))
            if forms:
                z.writestr(f"{skill}/library/templates/forms.json", json.dumps(forms, ensure_ascii=False, indent=0))
        print(f"{skill}.zip: {len(fs) + bool(forms)} files, {os.path.getsize(out) / 1e6:.1f} MB"
              + (f" ({len(forms)} form scripts in one file)" if forms else ""))
    if bad:
        print("STOP:", "; ".join(bad))
        sys.exit(1)


if __name__ == "__main__":
    main()
