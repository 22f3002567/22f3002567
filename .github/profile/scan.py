"""Reads one downloaded repository and reports which skills its code proves. It never runs that code."""
import ast, hashlib, json, os, re, warnings
from skills import SKILLS

warnings.filterwarnings("ignore")
SKIP_DIRS = {"node_modules", "venv", "env", "site-packages", "dist", "build", "out", "vendor", "__pycache__", "target", "coverage"}
CODE = {".py", ".ipynb", ".js", ".jsx", ".mjs", ".ts", ".tsx", ".vue", ".java", ".cpp", ".cc", ".cxx", ".hpp", ".c", ".sql", ".go", ".rs", ".kt", ".r", ".html", ".css", ".prisma"}
JS = {".js", ".jsx", ".mjs", ".ts", ".tsx", ".vue"}
SETUP = re.compile(r"(^|/)[\w.-]*(config|\.d)\.(m?js|ts)$|(^|/)(next-env\.d\.ts|setup\.py)$")
WEAK = re.compile(r"(^|/|_)(test|tests|demo|seed|example|old|backup)", re.I)
JS_IMPORT = re.compile(r"""(?:\bfrom\s*|\bimport\s*|\brequire\(\s*|\bimport\(\s*)['"]([^'"\n]+)['"]""")


def notebook(text):
    cells = json.loads(text).get("cells", [])
    src = ["".join(c.get("source") or []) for c in cells if c.get("cell_type") == "code"]
    return "\n".join(l if not l.lstrip().startswith(("!", "%", "?")) else "pass" if l == l.lstrip() else l[:len(l) - len(l.lstrip())] + "pass" for s in src for l in s.splitlines())


def clean(text, ext):
    """Drop comment lines, so commented-out code is never counted as proof."""
    if ext in (".py", ".ipynb", ".r"):
        return "\n".join("" if l.lstrip().startswith("#") else l for l in text.splitlines())
    if ext == ".sql":
        return "\n".join("" if l.lstrip().startswith("--") else l for l in text.splitlines())
    if ext in (".html",):
        return re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"(?ms)^\s*\{?/\*.*?\*/\}?", "", text)
    return "\n".join("" if l.lstrip().startswith("//") else l for l in text.splitlines())


def py_uses(text):
    """{module: times its imported names are really used}. An import that is never used scores 0."""
    trees = []
    try:
        trees = [ast.parse(text)]
    except (SyntaxError, ValueError, RecursionError):
        for part in re.split(r"\n(?=\S)", text):  # one broken notebook cell must not hide the rest
            try:
                trees.append(ast.parse(part))
            except (SyntaxError, ValueError, RecursionError):
                pass
    bound, used = {}, {}
    for t in trees:
        for n in ast.walk(t):
            if isinstance(n, ast.Import):
                for a in n.names:
                    bound.setdefault((a.asname or a.name).split(".")[0], set()).add(a.name)
            elif isinstance(n, ast.ImportFrom) and n.module and not n.level:
                for a in n.names:
                    bound.setdefault(a.asname or a.name, set()).add(n.module)
            elif isinstance(n, ast.Name):
                used[n.id] = used.get(n.id, 0) + 1
    out = {}
    for name, mods in bound.items():
        for m in mods:
            out[m] = out.get(m, 0) + used.get(name, 0)
    return out


def inside(module, wanted, sep):
    return any(module == w or module.startswith(w + sep) for w in wanted)


def read(root):
    files, seen = [], set()
    for base, dirs, names in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and (not d.startswith(".") or (d == ".github" and base == root)) and not os.path.islink(os.path.join(base, d)))
        for name in sorted(names):
            full = os.path.join(base, name)
            path = os.path.relpath(full, root).replace(os.sep, "/")
            ext = os.path.splitext(name)[1].lower()
            if os.path.islink(full) or ".min." in name:
                continue
            entry = dict(path=path, ext=ext, text="", lines=0, sha="")
            size = os.path.getsize(full)
            if (ext in CODE or name == "package.json") and 0 < size < (40_000_000 if ext == ".ipynb" else 1_500_000):
                raw = open(full, encoding="utf-8", errors="replace").read()
                sha = hashlib.sha1(raw.encode("utf-8", "replace")).hexdigest()[:10]
                if sha in seen:
                    continue  # the same file copied twice counts once
                seen.add(sha)
                try:
                    text = notebook(raw) if ext == ".ipynb" else raw
                except (ValueError, AttributeError, TypeError):
                    continue  # damaged notebook
                if ext in (".js", ".css") and max(map(len, text.splitlines() or [""])) > 5000:
                    continue  # squeezed library file, not his code
                entry.update(text=text if name == "package.json" else clean(text, ext), sha=sha if ext in CODE else "")
                entry["lines"] = sum(1 for l in entry["text"].splitlines() if l.strip())
            files.append(entry)
    return files


STARTER = re.compile(r"bootstrapped with|This template provides|Getting Started with Create React App|generated (by|with|using)", re.I)


def clean_readme(path):
    text = open(path, encoding="utf-8", errors="replace").read()[:20000]
    if STARTER.search(text[:600]):
        return ""  # written by a starter kit, not by me
    text = re.sub(r"(?s)```.*?```|<!--.*?-->|<[^>]+>|\]\([^)]*\)", " ", text)
    return " ".join(text.split())[:1500]


def scan(root, repo_name="", tags=()):
    files = read(root)
    for f in files:
        f["py"] = py_uses(f["text"]) if f["ext"] in (".py", ".ipynb") else {}
        f["js"] = set(JS_IMPORT.findall(f["text"])) if f["ext"] in JS else set()
    deps = set()
    for f in files:
        if f["path"].endswith("package.json"):
            try:
                d = json.loads(f["text"])
                deps |= set(d.get("dependencies") or {}) | set(d.get("devDependencies") or {})
            except (ValueError, AttributeError, TypeError):
                pass
    code = [f for f in files if f["ext"] in CODE]
    found = {}
    for s in SKILLS:
        points = {}

        def add(f, n):
            if n > 0:
                points[f["path"]] = points.get(f["path"], 0) + n

        if "lines" in s:
            mine = [f for f in code if f["ext"] in s["lines"] and not SETUP.search(f["path"])]
            if sum(f["lines"] for f in mine) >= 50:
                for f in mine:
                    add(f, f["lines"] / 10)
        for f in code:
            add(f, min(10, sum(n for m, n in f["py"].items() if inside(m, s.get("py", ()), "."))))
            add(f, 2 * any(inside(m, s.get("js", ()), "/") for m in f["js"]))
            if "text" in s:
                add(f, 3 * len(re.findall(s["text"], f["text"], re.I | re.M)))
        if "files" in s:
            for f in files:
                add(f, 3 * bool(re.search(s["files"], f["path"])))
        if "deps" in s and deps & set(s["deps"]):
            for f in code:
                add(f, 0.1 * (f["ext"] in JS))
        enough = code
        if "repo" in s and re.search(s["repo"], repo_name, re.I) and len(enough) >= 3:
            for f in enough:
                add(f, 1)
        if points and "needs" in s and not any(re.search(s["needs"], f["text"]) for f in code):
            continue
        if not points:
            if set(tags) & set(s.get("tags", ())) and code:
                found[s["name"]] = dict(score=1, path="", note="")
            continue
        if "usage" in s:
            for f in code:
                add(f, 2 * len(re.findall(s["usage"], f["text"], re.M)))
        if "count" in s:
            for f in code:
                add(f, 3 * len(re.findall(s["count"][0], f["text"], re.M)))
        if sum(points.values()) < 3:
            continue  # imported and barely touched: too thin to call proof
        best = max(points, key=lambda p: (points[p] * (0.3 if WEAK.search(p) and s["name"] != "Automated tests" else 1), p))
        spread = len(points) > 12 and points[best] < 0.2 * sum(points.values())
        note = ""
        if "count" in s:
            n = sum(len(re.findall(s["count"][0], f["text"], re.M)) for f in code)
            note = f"{n} {s['count'][1 if n == 1 else 2]}" if n else ""
        if "count_files" in s:
            n = sum(bool(re.search(s["count_files"][0], f["path"])) for f in files)
            note = f"{n} {s['count_files'][1 if n == 1 else 2]}" if n else ""
        found[s["name"]] = dict(score=round(sum(points.values()), 1), path="" if spread else best, note=note)
    nouns = [n for f in code for n in re.findall(r"^\s*(?:class|model) ([A-Z]\w+)|pgTable\(\s*[\"'](\w+)", f["text"], re.M)]
    nouns = list(dict.fromkeys((a or b).replace("_", " ") for a, b in nouns))[:80]
    about = next((clean_readme(os.path.join(root, n)) for n in ("README.md", "readme.md", "Readme.md") if os.path.isfile(os.path.join(root, n)) and not os.path.islink(os.path.join(root, n))), "")
    return dict(skills=found, nouns=nouns, about=about, sketch=sorted(f["sha"] for f in code if f["sha"] and f["lines"] > 5)[:150])
