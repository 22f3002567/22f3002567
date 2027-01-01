"""Refreshes README.md from my public GitHub repositories.

Pinned repositories become "Selected work". Skills found in real code become "Find the proof".
If anything important goes wrong it stops before saving, so the old page stays as it was.
Uses only the Python standard library.
"""
import html, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.request
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import card
from scan import STARTER, scan
from skills import AREAS, SKILLS

ROOT = os.path.dirname(os.path.dirname(HERE))
CACHE = os.path.join(HERE, "last-scan.json")
ORDER = {s["name"]: i for i, s in enumerate(SKILLS)}
AREA = {s["name"]: s["area"] for s in SKILLS}
TOP = {s["name"] for s in SKILLS if s.get("top")}
FIELDS = "name url description homepageUrl isPrivate isFork isArchived isEmpty diskUsage pushedAt owner{login} defaultBranchRef{name} repositoryTopics(first:20){nodes{topic{name}}}"
same = lambda a, b: re.sub(r"[^a-z0-9]", "", a.lower()) == re.sub(r"[^a-z0-9]", "", b.lower())


def stop(message):
    print(f"::error::{message}")
    sys.exit(1)


# ---------------------------------------------------------------- GitHub
def ask(query, variables, must=True):
    body = json.dumps({"query": query, "variables": variables}).encode()
    for wait in (0, 5, 20):
        time.sleep(wait)
        try:
            req = urllib.request.Request("https://api.github.com/graphql", body, {"Authorization": "bearer " + os.environ["GITHUB_TOKEN"], "User-Agent": "profile-updater"})
            data = json.load(urllib.request.urlopen(req, timeout=40))
            if data.get("data", {}).get("user"):
                return data["data"]["user"]
            problem = data.get("errors")
        except (OSError, ValueError) as e:
            problem = e
        print("GitHub did not answer properly:", problem)
        if not must:
            return None
    stop("GitHub could not be reached. The page was left unchanged and will be tried again on the next run.")


def pins_on_page(page, repos):
    """Backup: read the pins from the public profile page, for my own repositories."""
    if "Popular repositories" in page:
        return []  # GitHub shows this heading when nothing is pinned
    names = [m.group(1) for part in page.split("pinned-item-list-item ")[1:] if (m := re.search(r'href="/([\w.-]+/[\w.-]+)"', part))]
    return [r for n in dict.fromkeys(names) for r in repos if f'{r["owner"]["login"]}/{r["name"]}'.lower() == n.lower()]


def fetch_pins(user, repos):
    u = ask("query($u:String!){user(login:$u){pinnedItems(first:6,types:REPOSITORY){nodes{...on Repository{%s}}}}}" % FIELDS, {"u": user}, must=False)
    if u and u.get("pinnedItems"):
        return [n for n in u["pinnedItems"]["nodes"] if n]
    print("::warning::The pins could not be read the normal way. Reading them from the profile page instead.")
    try:
        req = urllib.request.Request("https://github.com/" + user, headers={"User-Agent": "profile-updater"})
        return pins_on_page(urllib.request.urlopen(req, timeout=40).read().decode("utf-8", "replace"), repos)
    except OSError as e:
        stop(f"The pinned repositories could not be read ({e}). The page was left unchanged.")


def fetch(user):
    repos, after = [], None
    while True:
        u = ask("query($u:String!,$a:String){user(login:$u){repositories(first:100,after:$a,privacy:PUBLIC,ownerAffiliations:OWNER){nodes{%s} pageInfo{hasNextPage endCursor}}}}" % FIELDS, {"u": user, "a": after})
        repos += [n for n in u["repositories"]["nodes"] if n]
        page = u["repositories"]["pageInfo"]
        if not page["hasNextPage"]:
            return repos, fetch_pins(user, repos)
        after = page["endCursor"]


def download(repo, folder):
    subprocess.run(["git", "clone", "-q", "--depth", "1", "--single-branch", "--no-recurse-submodules", repo["url"] + ".git", folder],
                   check=True, timeout=240, env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1", "GITHUB_TOKEN": ""})


# ---------------------------------------------------------------- choosing
def key(repo):
    return f'{repo["owner"]["login"]}/{repo["name"]}'


def choose(repos, pins, settings, user):
    """Which repositories count. A pin always wins over the hide list."""
    hide = [h.lower() for h in settings.get("hide", [])]
    usable = lambda r: not (r["isPrivate"] or r["isEmpty"]) and r["url"].startswith("https://github.com/") and not same(r["name"], user)
    pins = [r for r in pins if usable(r)]
    pinned = {key(r) for r in pins}
    rest = [r for r in repos if usable(r) and key(r) not in pinned and not r["isFork"] and not r["isArchived"] and r["name"].lower() not in hide]
    return pins, rest


def scan_all(repos, old):
    import hashlib
    rules = hashlib.sha1(b"".join(open(os.path.join(HERE, f), "rb").read() for f in ("skills.py", "scan.py"))).hexdigest()[:10]
    fresh = {}
    for r in repos:
        k, before = key(r), old.get(key(r))
        tags = [t["topic"]["name"] for t in r["repositoryTopics"]["nodes"]]
        stamp = [r["pushedAt"], rules, tags]
        if before and before["stamp"] == stamp:
            fresh[k] = before
            continue
        if (r.get("diskUsage") or 0) > 600_000:
            print(f"::warning::{k} is over 600 MB, so it was skipped.")
            continue
        folder = tempfile.mkdtemp()
        try:
            download(r, os.path.join(folder, "r"))
            fresh[k] = dict(stamp=stamp, intro=first_line(os.path.join(folder, "r")), **scan(os.path.join(folder, "r"), r["name"], tags))
            print("read", k, "->", ", ".join(fresh[k]["skills"]) or "no skills found")
        except (subprocess.SubprocessError, OSError) as e:
            print(f"::warning::{k} could not be read ({type(e).__name__}). " + ("Using the last good reading." if before else "Leaving it out this time."))
            if before:
                fresh[k] = before
        finally:
            shutil.rmtree(folder, ignore_errors=True)
    return fresh


def first_line(folder):
    """The first real sentence of a README, used only when a project has no description."""
    for name in ("README.md", "readme.md", "Readme.md"):
        p = os.path.join(folder, name)
        if os.path.isfile(p) and not os.path.islink(p):
            text = re.sub(r"(?s)```.*?```|<!--.*?-->|<[^>]+>", " ", open(p, encoding="utf-8", errors="replace").read()[:20000])
            for block in re.split(r"\n\s*\n", text):
                b = " ".join(block.split())
                if STARTER.search(b):
                    return ""  # text written by a starter kit, not by me
                if len(b) > 40 and not re.match(r"[#|>!\[*+\-`=]|\d+\.", b) or re.match(r"\*\*\w", b) and len(b) > 60:
                    b = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", b)
                    b = re.sub(r"[*_`]{1,3}", "", b).strip()
                    return b if len(b) <= 170 else re.sub(r"\s\S*$", "", b[:165]) + "..."
    return ""


def drop_copies(pins, rest, scans):
    """If two repositories hold mostly the same files, keep the pinned one, or the newer one."""
    kept = []
    for r in pins + sorted(rest, key=lambda r: r["pushedAt"] or "", reverse=True):
        a = set(scans.get(key(r), {}).get("sketch", []))
        twin = next((k for k in kept if len(a) >= 5 and len(a & set(scans.get(key(k), {}).get("sketch", []))) >= 0.6 * min(len(a), len(scans[key(k)]["sketch"]) or 1)), None) if r not in pins else None
        if twin:
            print(f'{key(r)} is a copy of {key(twin)}, so it is not listed twice.')
        else:
            kept.append(r)
    return [r for r in rest if r in kept]


# ---------------------------------------------------------------- writing
esc = lambda s: html.escape(" ".join(str(s or "").split()), quote=True)


def web(url):
    return url if re.match(r"https?://[^\s\"'<>]+$", url or "") else ""


def title_of(name, settings, user):
    t = settings_for(name, settings).get("title")
    if t:
        return t
    t = re.sub(r"[-_]+", " ", re.sub(re.escape(user), "", name, flags=re.I)).strip() or name
    return t[0].upper() + t[1:]


def settings_for(name, settings):
    return next((v for k, v in settings.get("projects", {}).items() if k.lower() == name.lower()), {})


def main_skills(found):
    names = sorted((n for n in found if n in TOP), key=lambda n: -found[n]["score"])[:4]
    return sorted(names, key=ORDER.get)


def picture(name, title, area, mine, used, text, scanned, topics):
    """My own file if there is one. Otherwise draw what the project is about."""
    chosen = str(mine.get("picture") or "")
    own = [f"assets/{f}" for f in sorted(os.listdir(os.path.join(ROOT, "assets"))) if os.path.splitext(f)[0].lower() == name.lower()]
    for p in [chosen] + ([] if chosen in card.DRAW else own):
        if p and ".." not in p and os.path.isfile(os.path.join(ROOT, p)):
            return p
    which = card.theme(title + " " + name, f'{mine.get("kind", "")} {text}', topics, scanned.get("about", ""), scanned.get("nouns", []), area, chosen)
    print(f'picture for {name}: {which}')
    p = f"assets/auto/{re.sub(r'[^A-Za-z0-9._-]', '-', name)}.svg"
    used.add(os.path.basename(p))
    os.makedirs(os.path.join(ROOT, "assets/auto"), exist_ok=True)
    with open(os.path.join(ROOT, p), "w", encoding="utf-8") as f:
        f.write(card.draw(name, which, mine.get("kind") or title))
    return p


def cell(name, settings, user, used, repo=None, scanned=None, text="", note="", url=""):
    mine, scanned = settings_for(name, settings), scanned or {}
    found = scanned.get("skills", {})
    title = title_of(name, settings, user) if not note else text[0]
    skills = main_skills(found)
    area = max(AREAS, key=lambda a: sum(v["score"] for n, v in found.items() if AREA.get(n) == a and a != "Languages")) if found else "Practice"
    if found and not any(AREA.get(n) not in (None, "Languages") for n in found):
        area = "Languages"
    link = web(mine.get("link")) or web(repo and repo.get("homepageUrl")) or url
    open_, close = (f'<a href="{esc(link)}">', "</a>") if link else ("", "")
    body = mine.get("text") or (text[1] if note else text) or (("Built with " + ", ".join(skills) + ".") if skills else "")
    topics = [t["topic"]["name"] for t in repo["repositoryTopics"]["nodes"]] if repo else []
    img = picture(name, title, area, mine, used, body, scanned, topics)
    out = [f'{open_}<img src="{quote(img)}" width="100%" alt="{esc(mine.get("kind") or title)}">{close}', f"<h3>{open_}{esc(title)}{close}</h3>"]
    if mine.get("kind"):
        out.append(f'<p><b>{esc(mine["kind"])}</b></p>')
    if body:
        out.append(f"<p>{esc(body)}</p>")
    last = f'<b>{esc(mine["strong"])}</b> ' if mine.get("strong") and not note else f"<b>{esc(note)}</b> " if note else ""
    last += esc(mine.get("result")) if not note else ""
    if url and link != url:
        last += f' <a href="{esc(url)}">Code</a>'
    if last.strip():
        out.append(f"<p>{last.strip()}</p>")
    if skills:
        out.append(f"<p><sub>{esc(', '.join(skills))}</sub></p>")
    return "\n".join(out)


def front_row(pins, rest, settings):
    """Pinned repositories. If nothing is pinned: the fallback list, then the newest work."""
    want = [w.lower() for w in settings.get("if_nothing_is_pinned", [])]
    listed = sorted((r for r in rest if r["name"].lower() in want), key=lambda r: want.index(r["name"].lower()))
    return (pins or listed or sorted(rest, key=lambda r: r["pushedAt"] or "", reverse=True)[:4])[:6]


def grid(cells):
    rows = []
    for i in range(0, len(cells), 2):
        pair = cells[i:i + 2] + [""] * (2 - len(cells[i:i + 2]))
        rows.append("<tr>\n" + "\n".join(f'<td width="50%" valign="top">\n{c}\n</td>' for c in pair) + "\n</tr>")
    return "<table>\n" + "\n".join(rows) + "\n</table>" if rows else ""


def projects(shown, rest, scans, settings, user, used):
    """The front row, then every other public repository behind a click."""
    def full(r):
        got = scans.get(key(r), {})
        return cell(r["name"], settings, user, used, r, got, r["description"] or got.get("intro", ""), url=r["url"])

    front, more, taken = [full(r) for r in shown], [], {key(r) for r in shown}
    for c in settings.get("coming_soon", []):
        if any(same(c["repo"], r["name"]) for r in shown):
            continue
        public = next((r for r in rest if same(c["repo"], r["name"])), None)
        if public:
            taken.add(key(public))
        drawn = cell(c["repo"], settings, user, used, public, scans.get(key(public)) if public else None, text=(c.get("title") or c["repo"], c.get("text", "")), note=c.get("note") or "In progress.", url=public["url"] if public else "")
        (front if len(front) < 6 else more).append(drawn)
    others = sorted((r for r in rest if key(r) not in taken), key=lambda r: r["pushedAt"] or "", reverse=True)
    known = [w.lower() for w in settings.get("projects", {})]  # my own order in settings.json first, then the newest
    others.sort(key=lambda r: known.index(r["name"].lower()) if r["name"].lower() in known else -1)
    total = len(more) + len(others)
    room = max(0, int(settings.get("more_with_pictures", 20)) - len(more))
    more += [full(r) for r in others[:room]]
    out = grid(front)
    if total:
        plain = "".join(f'<li><a href="{esc(r["url"])}">{esc(title_of(r["name"], settings, user))}</a>{": " + esc(r["description"]) if r["description"] else ""}</li>\n' for r in others[room:])
        out += f'\n\n<details>\n<summary><b>See {total} more project{"s" if total > 1 else ""}</b></summary>\n<br>\n\n{grid(more)}\n' + (f"\n<ul>\n{plain}</ul>\n" if plain else "") + "\n</details>"
    return out


def proof(shown, pins, rest, scans, settings, user):
    pinned = {key(r) for r in shown}
    table = {}
    for r in pins + rest:
        for name, f in scans.get(key(r), {}).get("skills", {}).items():
            if name in ORDER:
                table.setdefault(name, []).append((f["score"] * (2 if key(r) in pinned else 1), r, f))
    rows = {}
    for name, hits in table.items():
        hits.sort(key=lambda h: (-h[0], h[1]["name"]))
        good = [h for h in hits if h[0] >= 0.05 * hits[0][0] or h[2]["score"] >= 60][:3]
        links = []
        for _, r, f in good:
            branch = (r["defaultBranchRef"] or {}).get("name") or "HEAD"
            url = r["url"] + (f'/blob/{quote(branch, safe="/")}/{quote(f["path"])}' if f["path"] else "")
            links.append(f'<a href="{esc(url)}">{esc(title_of(r["name"], settings, user))}</a>' + (f' ({esc(f["note"])})' if f["note"] else ""))
        rows[name] = links
    for e in settings.get("extra_proof", []):
        if e.get("skill") and web(e.get("url")):
            rows.setdefault(e["skill"], []).insert(0, f'<a href="{esc(e["url"])}">{esc(e.get("title") or "Open")}</a>')
    names = sorted(rows, key=lambda n: ORDER.get(n, 999))
    extra = {e.get("skill") for e in settings.get("extra_proof", [])}
    top = [n for n in names if n in TOP or n in extra and n not in ORDER]
    more = [n for n in names if n not in top]
    if len(top) < 6:
        top, more = names, []

    def draw(names):
        out = ["<table>"]
        for a in AREAS + ["Other"]:
            mine = [n for n in names if AREA.get(n, "Other") == a]
            if mine:
                out.append(f'<tr><th colspan="2" align="left">{esc(a)}</th></tr>')
                out += [f"<tr><td>{esc(n)}</td><td>{', '.join(rows[n])}</td></tr>" for n in mine]
        return "\n".join(out + ["</table>"])

    if not names:
        return ""
    return draw(top) + (f"\n\n<details>\n<summary>More skills ({len(more)})</summary>\n<br>\n\n{draw(more)}\n\n</details>" if more else "")


def links(settings):
    """The line of links under my degrees. An entry with an empty address is simply not shown."""
    out = []
    for l in settings.get("links", []):
        name, url = str(l.get("name") or "").strip(), str(l.get("url") or "").strip()
        if not name or not url:
            continue
        if re.fullmatch(r"[^@\s/:]+@[^@\s/:]+\.\w+", url):
            url = "mailto:" + url
        elif not re.match(r"[a-z][a-z0-9+.-]*:", url, re.I):
            url = "https://" + url.lstrip("/")
        if not (web(url) or re.fullmatch(r"mailto:[^@\s\"'<>]+@[^@\s\"'<>]+", url)):
            print(f"::warning::The link called {name} does not look right, so it was left out.")
            continue
        out.append(f'<a href="{esc(url)}">{esc(name)}</a>')
    status = f'<p>{esc(settings["status"])}</p>\n' if settings.get("status") else ""
    return status + (f'<p>{" &nbsp;&nbsp; ".join(out)}</p>' if out else "")


def put(text, label, new):
    a, b = f"<!-- {label}:START -->", f"<!-- {label}:END -->"
    if text.count(a) != 1 or text.count(b) != 1 or text.index(a) > text.index(b):
        stop(f'README.md must contain "{a}" and "{b}" once each, in that order. Put them back and run again.')
    return text[:text.index(a) + len(a)] + "\n" + new + "\n" + text[text.index(b):]


def load_settings():
    try:
        s = json.load(open(os.path.join(ROOT, "settings.json"), encoding="utf-8-sig"))
        assert isinstance(s, dict)
        return s
    except FileNotFoundError:
        return {}
    except (ValueError, AssertionError) as e:
        stop(f"settings.json has a typing mistake: {e}. Usually a missing comma or quote. The page was left unchanged.")


def main():
    user = os.environ.get("GITHUB_REPOSITORY_OWNER") or stop("No user name given.")
    settings = load_settings()
    repos, pins = fetch(user)
    if not repos and not pins:
        stop("GitHub returned no public repositories. That looks wrong, so nothing was changed.")
    pins, rest = choose(repos, pins, settings, user)
    try:
        old = json.load(open(CACHE, encoding="utf-8"))
    except (OSError, ValueError):
        old = {}
    scans = scan_all(pins + rest, old)
    rest = drop_copies(pins, rest, scans)
    path, used = os.path.join(ROOT, "README.md"), set()
    before = open(path, encoding="utf-8").read()
    shown = front_row(pins, rest, settings)
    work, table = projects(shown, rest, scans, settings, user, used), proof(shown, pins, rest, scans, settings, user)
    if not table and "<table>" in before:
        stop("No skills were found at all. That looks wrong, so nothing was changed.")
    after = put(put(put(before, "LINKS", links(settings)), "PROJECTS", work), "PROOF", table)
    if after != before:
        open(path, "w", encoding="utf-8", newline="\n").write(after)
    auto = os.path.join(ROOT, "assets/auto")
    for f in os.listdir(auto) if os.path.isdir(auto) else []:
        if f not in used:
            os.remove(os.path.join(auto, f))
    json.dump(scans, open(CACHE, "w", encoding="utf-8", newline="\n"), indent=0, sort_keys=True)
    print("Page refreshed." if after != before else "Page already up to date.")


if __name__ == "__main__":
    main()
