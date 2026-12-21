#!/usr/bin/env python3
"""Agent Project Launcher — portable, dependency-free project launcher."""
import argparse
import contextlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
from functools import cached_property
from pathlib import Path
import platform
import re
import shutil
import hashlib
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import zipfile
import unicodedata
import webbrowser
from dataclasses import dataclass, field

VERSION = "1.0.2"
HOME = Path.home()
BASE = HOME / ".agent-project-launcher"
CONFIG = BASE / "config.json"
FAV = BASE / "favorites.json"
HIST = BASE / "history.json"
UPDATE = BASE / "update.json"
REPO = "SeBytev3/agent-project-launcher"
RELEASES = f"https://github.com/{REPO}/releases"
WIN = os.name == "nt"
MAC = sys.platform == "darwin"
ESC = "\x1b["
RESET = ESC + "0m"
EXCLUDED = {"node_modules", "vendor", ".git", ".idea", ".vscode", "__pycache__"}

# Palette (matches docs/assets/terminal-preview.png).
ACCENT = "38;2;61;198;184"
LIGHT = "38;2;237;235;232"
MUTED = "38;2;150;150;160"
DIM = "38;2;92;97;107"
GREEN = "38;2;130;201;156"
STACK = "38;2;154;182;189"
STAR = "38;2;232;196;104"
ROSE = "38;2;235;128;150"
SEL_FG = "38;2;209;248;239"
BG_BASE = "48;2;17;28;39"
BG_BAR = "48;2;27;43;56"
BG_INPUT = "48;2;24;39;46"
BG_SEL = "48;2;22;57;61"
GROUP_COLORS = [ACCENT, "38;2;125;180;235", STAR, "38;2;158;206;106", "38;2;192;160;235", ROSE]
THEME = {"color": not os.environ.get("NO_COLOR"), "background": True}


def paint(s, style=LIGHT):
    return ESC + style + "m" + s + RESET if THEME["color"] else s


def sgr(fg=LIGHT, bg=BG_BASE, bold=False):
    if not THEME["color"]:
        return ESC + "0" + (";1" if bold else "") + (";7" if bg == BG_SEL else "") + "m"
    parts = ["0", "1"] if bold else ["0"]
    parts.append(fg)
    if bg and (bg != BG_BASE or THEME["background"]):
        parts.append(bg)
    return ESC + ";".join(parts) + "m"


def clean(s):
    return "".join(c if c.isprintable() else " " for c in str(s))


def fold(s):
    return "".join(c for c in unicodedata.normalize("NFKD", str(s)) if not unicodedata.combining(c)).casefold()


def cells(s):
    return sum(0 if unicodedata.combining(c) else 2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def fit(s, width):
    s = clean(s)
    if width <= 0:
        return ""
    if cells(s) > width:
        result = ""
        for c in s:
            if cells(result + c) > max(0, width - 1):
                break
            result += c
        s = result + "…"
    return s + " " * max(0, width - cells(s))


def wrap_cells(s, width):
    s = clean(s)
    width = max(1, width)
    if not s:
        return [""]
    out, line = [], ""
    for c in s:
        if cells(line + c) > width and line:
            out.append(line)
            line = ""
        line += c
    return out + [line]


def wrap_tokens(tokens, width):
    """Greedy wrap that prefers token boundaries and splits only oversized tokens."""
    width = max(1, width)
    out, line = [], ""
    for t in tokens:
        if cells((line + t).rstrip()) <= width:
            line += t
            continue
        if line.strip():
            out.append(line.rstrip())
        parts = wrap_cells(t, width)
        out += parts[:-1]
        line = parts[-1]
    out.append(line.rstrip())
    return out


def wrap_words(s, width):
    return wrap_tokens(re.findall(r"\S+\s*", clean(s)) or [""], width)


def wrap_path(s, width):
    return wrap_tokens(re.findall(r"[^/\\]*[/\\]|[^/\\]+", clean(s)) or [""], width)


def short_path(p):
    try:
        rel = Path(p).relative_to(HOME)
    except ValueError:
        return str(p)
    return "~" if str(rel) == "." else "~" + os.sep + str(rel)


def read_json(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise RuntimeError(f"{path} is not valid JSON: {e}") from None


def save_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def expand(s):
    return Path(os.path.expandvars(os.path.expanduser(str(s)))).absolute()


def canonical(p):
    try:
        return os.path.normcase(str(Path(p).resolve()))
    except OSError:
        return os.path.normcase(os.path.abspath(p))


def read_paths(path):
    try:
        v = read_json(path, [])
    except (OSError, RuntimeError):
        return []
    return [str(x) for x in v if isinstance(x, str)] if isinstance(v, list) else ([v] if isinstance(v, str) else [])


def contains(items, path):
    return any(canonical(x) == canonical(path) for x in items)


def tags(path):
    result = []
    def add(t):
        if t not in result:
            result.append(t)
    dirs = [path] + [path / n for n in ("frontend", "front", "client", "web", "backend", "back", "api", "server", "app", "apps")]
    for d in dirs:
        if not d.is_dir():
            continue
        if (d/"artisan").is_file():
            add("Laravel")
        elif (d/"composer.json").is_file() or (d/"index.php").is_file():
            add("PHP")
        if (d/"package.json").is_file():
            try:
                pkg = read_json(d/"package.json", {})
                deps = set(pkg.get("dependencies") or {}) | set(pkg.get("devDependencies") or {})
            except (OSError, RuntimeError, AttributeError, TypeError):
                deps = set()
            frameworks = {"next":"Next.js","react":"React","vue":"Vue","nuxt":"Nuxt","@angular/core":"Angular","svelte":"Svelte","remotion":"Remotion","express":"Express","@nestjs/core":"NestJS","vite":"Vite"}
            found = [name for dep, name in frameworks.items() if dep in deps]
            for name in found or ["Node.js"]:
                add(name)
        for marker in ("requirements.txt","pyproject.toml","Pipfile","manage.py"):
            f = d/marker
            if f.is_file():
                add("Python")
                if marker == "manage.py":
                    add("Django")
                else:
                    try:
                        if re.search(r"\bfastapi\b", f.read_text(errors="replace"), re.I):
                            add("FastAPI")
                    except OSError:
                        pass
        for marker, name in (("Dockerfile","Docker"),("compose.yaml","Docker"),("compose.yml","Docker"),("docker-compose.yml","Docker"),("docker-compose.yaml","Docker"),("go.mod","Go"),("Cargo.toml","Rust"),("pom.xml","Java"),("build.gradle","Java"),("Package.swift","Swift")):
            if (d/marker).exists():
                add(name)
        if any(d.glob("*.csproj")):
            add(".NET")
    if not result and (path/"index.html").is_file():
        add("HTML")
    return " + ".join(result or ["General"])


def is_project(path):
    """True when a folder carries a repository or a recognised stack marker."""
    return (path/".git").exists() or tags(path) != "General"


def suggest_mode(path):
    """'children' when the folder looks like a container of projects, else 'project'."""
    if is_project(path):
        return "project"
    try:
        children = [c for c in path.iterdir() if c.is_dir() and not c.name.startswith(".") and c.name not in EXCLUDED]
    except OSError:
        return "project"
    return "children" if any(is_project(c) for c in children[:200]) else "project"


def branch(path):
    if not (path/".git").exists():
        return ""
    if not shutil.which("git"):
        return "Git"
    try:
        proc = subprocess.run(["git","-C",str(path),"branch","--show-current"], capture_output=True, text=True, timeout=3)
        return proc.stdout.strip() or ("detached" if proc.returncode == 0 else "Git")
    except (OSError, subprocess.TimeoutExpired):
        return "Git"


def nginx_blocks(raw):
    for m in re.finditer(r"\bserver\s*\{", raw):
        depth = 1
        for i in range(m.end(), len(raw)):
            if raw[i] == "{":
                depth += 1
            elif raw[i] == "}":
                depth -= 1
                if depth == 0:
                    yield raw[m.end():i]
                    break


def configured_hosts(config):
    """Parse common enabled Laragon/Apache/Nginx vhosts; never guess domains."""
    roots = []
    laragon = config.get("laragon", {}).get("path")
    if laragon:
        p = expand(laragon)
        roots += [("apache",p/"etc/apache2/sites-enabled"),("nginx",p/"etc/nginx/sites-enabled")]
    for entry in config.get("vhostDirs", []):
        if entry.get("engine") in ("apache","nginx"):
            roots.append((entry["engine"],expand(entry["path"])))
    results = []
    for engine, folder in roots:
        if not folder.is_dir():
            continue
        for file in folder.iterdir():
            if not file.is_file() or file.suffix not in (".conf","") or file.name.startswith("."):
                continue
            try:
                raw = re.sub(r"(?m)^\s*#.*$", "", file.read_text(errors="replace"))
            except OSError:
                continue
            blocks = re.findall(r"(?is)<VirtualHost\b[^>]*>.*?</VirtualHost>", raw) if engine == "apache" else nginx_blocks(raw)
            for b in blocks:
                if engine == "apache":
                    names = re.findall(r"(?im)^\s*Server(?:Name|Alias)\s+([^\r\n#]+)", b)
                    docs = re.findall(r'(?im)^\s*DocumentRoot\s+("[^"]+"|[^\s#]+)', b)
                    https = bool(re.search(r"(?im)^\s*SSLEngine\s+on\b|<VirtualHost[^>]*:443\b",b))
                else:
                    names = re.findall(r"(?im)\bserver_name\s+([^;]+);",b)
                    docs = re.findall(r'(?im)\broot\s+("[^"]+"|[^;\s]+)\s*;',b)
                    https = bool(re.search(r"(?im)\blisten\s+[^;]*\b443\b",b))
                for doc in docs:
                    doc = Path(doc.strip('"\''))
                    if not doc.is_absolute():
                        continue
                    for group in names:
                        for name in group.split():
                            name = name.strip('"\'')
                            if re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.-]*\.[a-zA-Z0-9-]+(?::\d+)?", name):
                                results.append((canonical(doc),("https" if https else "http")+"://"+name))
    return results


@dataclass
class Project:
    path: Path
    group: str
    stack: str
    git: str
    urls: list
    key: str = field(default="", compare=False)

    @property
    def name(self):
        return self.path.name or str(self.path)

    @cached_property
    def search_text(self):
        return fold(" ".join((self.name, str(self.path), self.group, self.stack, self.git)))


def make_project(path, group, hosts):
    path = Path(path)
    root = canonical(path)
    urls = []
    for doc, url in hosts:
        try:
            if os.path.commonpath([root,doc]) == root and url not in urls:
                urls.append(url)
        except ValueError:
            pass
    return Project(path, group, tags(path), branch(path), sorted(urls,key=lambda u:(not u.startswith("https:"),u)), root)


def discover(cfg, favorites, history):
    hosts = configured_hosts(cfg)
    candidates, seen = [], set()
    excludes = EXCLUDED | set(cfg.get("excludedFolders", []))
    for root in cfg.get("roots", []):
        path = expand(root["path"])
        if not path.is_dir():
            continue
        try:
            children = [path] if root.get("mode") == "project" else sorted(path.iterdir(), key=lambda p:p.name.casefold())
        except OSError:
            continue
        for child in children:
            if not child.is_dir() or child.name in excludes or (root.get("mode") != "project" and child.name.startswith(".")):
                continue
            key = canonical(child)
            if key not in seen:
                candidates.append((child, root.get("name") or path.name))
                seen.add(key)
    for name in favorites + history:
        p = expand(name)
        if p.is_dir() and canonical(p) not in seen:
            candidates.append((p, "EXTERNAL"))
            seen.add(canonical(p))
    # Stack and Git detection is I/O bound; scan folders concurrently, keep order.
    with ThreadPoolExecutor(max_workers=max(1, min(8, len(candidates)))) as pool:
        return list(pool.map(lambda c: make_project(c[0], c[1], hosts), candidates))


def enable_vt():
    if WIN:
        import ctypes
        k = ctypes.windll.kernel32
        handle = k.GetStdHandle(-11)
        mode = ctypes.c_uint()
        if k.GetConsoleMode(handle, ctypes.byref(mode)):
            k.SetConsoleMode(handle, mode.value | 4)


def enter_screen():
    sys.stdout.write(ESC+"?1049h"+ESC+"?25l"+sgr()+ESC+"2J")
    sys.stdout.flush()


def leave_screen():
    sys.stdout.write(RESET+ESC+"2J"+ESC+"H"+ESC+"?25h"+ESC+"?1049l")
    sys.stdout.flush()


@contextlib.contextmanager
def screen():
    enable_vt()
    enter_screen()
    try:
        yield
    finally:
        leave_screen()


def keypress(changed=None):
    """Read one key. With `changed`, poll it while idle and return RESIZE when it is true."""
    if WIN:
        import msvcrt
        while changed and not msvcrt.kbhit():
            if changed():
                return "RESIZE"
            time.sleep(0.05)
        c = msvcrt.getwch()
        if c in ("\x00","\xe0"):
            return {"H":"UP","P":"DOWN","I":"PGUP","Q":"PGDN","G":"HOME","O":"END"}.get(msvcrt.getwch(),"")
    else:
        import select
        import termios
        import tty
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            while changed and not select.select([fd],[],[],0.1)[0]:
                if changed():
                    return "RESIZE"
            first = os.read(fd,1)
            if not first:
                return "ESC"
            c = first.decode("utf-8", errors="ignore")
            if not c and first[0] >= 128:
                size = 2 if first[0] < 224 else 3 if first[0] < 240 else 4
                c = (first + b"".join(os.read(fd,1) for _ in range(size-1))).decode("utf-8",errors="ignore")
            if c == "\x1b":
                seq = b""
                while select.select([fd],[],[],0.04)[0] and len(seq)<10:
                    seq += os.read(fd,1)
                    if seq[-1:] in b"~ABCDHF":
                        break
                return {b"[A":"UP",b"[B":"DOWN",b"[5~":"PGUP",b"[6~":"PGDN",b"[H":"HOME",b"[F":"END",b"OH":"HOME",b"OF":"END",b"[1~":"HOME",b"[4~":"END"}.get(seq,"ESC")
        finally:
            termios.tcsetattr(fd,termios.TCSADRAIN,old)
    if c == "\x03":
        raise KeyboardInterrupt
    return {"\r":"ENTER","\n":"ENTER","\t":"TAB","\x1b":"ESC","\x08":"BACK","\x7f":"BACK"}.get(c,c)


def choose_folder():
    try:
        import tkinter as tk
        from tkinter import filedialog
        root = tk.Tk()
        root.withdraw()
        try:
            root.attributes("-topmost",True)
            name = filedialog.askdirectory(title="Select a project or a folder of projects", initialdir=str(HOME))
            return name or ""
        finally:
            root.destroy()
    except Exception:
        return ""


AGENTS = {
    "claude": {"name": "Claude Code", "command": "claude", "new": [], "continue": ["--continue"], "resume": ["--resume"], "plan": ["--permission-mode", "plan"]},
    "codex": {"name": "Codex CLI", "command": "codex", "new": [], "continue": ["resume", "--last"], "resume": ["resume"]},
    "antigravity": {"name": "Antigravity CLI", "command": "agy", "new": [], "continue": ["--continue"], "plan": ["--mode", "plan"]},
}

def get_agents(cfg):
    # Built-ins cannot be silently overridden; additional profiles are explicit user configuration.
    profiles = dict(AGENTS)
    for entry in cfg.get("customAgents", []):
        key = entry.get("id")
        if (isinstance(key,str) and key and key not in profiles and
            isinstance(entry.get("command"),str) and entry["command"] and
            isinstance(entry.get("name"),str) and
            all(isinstance(v,list) and all(isinstance(a,str) for a in v)
                for k,v in entry.items() if k in ("new","continue","resume","plan"))):
            profiles[key] = dict(entry, new=entry.get("new",[]))
    return profiles

def available_agents(cfg):
    return {key:value for key,value in get_agents(cfg).items() if shutil.which(value["command"])}

def agent_args(profile, mode):
    if mode not in profile:
        raise ValueError(f"{profile['name']} does not support this launcher action.")
    return list(profile[mode])

def launch_command(name, args, cwd=None, wait=True):
    exe = shutil.which(name)
    if not exe:
        raise RuntimeError(f"Not found: {name} in PATH.")
    # Avoid passing shell metacharacters to Windows batch shims.
    if WIN and Path(exe).suffix.lower() in (".cmd",".bat"):
        if name == "code":
            native = Path(exe).parent.parent / "Code.exe"
            if native.is_file():
                exe = str(native)
        if Path(exe).suffix.lower() in (".cmd",".bat") and any(
            any(c in str(value) for c in '&|<>^%!"\r\n') for value in [exe,*args]
        ):
            raise RuntimeError("Unsafe argument for a Windows batch shim. Use a native executable.")
    if wait:
        return subprocess.run([exe,*map(str,args)],cwd=cwd).returncode
    subprocess.Popen([exe,*map(str,args)],cwd=cwd)
    return 0


def open_folder(p):
    if WIN:
        os.startfile(str(p))
    else:
        launch_command("open" if MAC else "xdg-open",[p],wait=False)


def edit_file(p):
    """Open a file in VS Code, or in the system's default application without it."""
    if shutil.which("code"):
        launch_command("code",[p],wait=False)
    else:
        open_folder(p)


def shell_here(path):
    if WIN and shutil.which("wt"):
        launch_command("wt",["-w","new","new-tab","-d",path],wait=False)
    else:
        shell = os.environ.get("SHELL") or ("powershell" if WIN else "sh")
        subprocess.run([shell],cwd=path)


# ---------------------------------------------------------------- updates

def parse_version(v):
    m = re.fullmatch(r"v?(\d+)\.(\d+)\.(\d+)", str(v).strip())
    return tuple(map(int, m.groups())) if m else None


def http_get(url, timeout=5):
    req = urllib.request.Request(url, headers={"User-Agent": "agent-project-launcher", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def fetch_latest():
    """Latest stable release from the GitHub API: tag, page URL and download URLs."""
    data = json.loads(http_get(f"https://api.github.com/repos/{REPO}/releases/latest"))
    tag = data.get("tag_name", "")
    prefix = f"{RELEASES}/download/{tag}/"
    assets = {a.get("name"): a.get("browser_download_url") for a in data.get("assets", [])
              if str(a.get("browser_download_url", "")).startswith(prefix)}
    return {"tag": tag, "url": data.get("html_url") or f"{RELEASES}/tag/{tag}", "assets": assets}


def check_update(force=False, now=None):
    """Return release info when a newer version exists. The answer is cached for a day."""
    now = time.time() if now is None else now
    try:
        cached = read_json(UPDATE, {})
    except (OSError, RuntimeError):
        cached = {}
    info = cached.get("release") if isinstance(cached, dict) else None
    if force or not info or now - cached.get("checked", 0) > 86400:
        info = fetch_latest()
        with contextlib.suppress(OSError):
            save_json(UPDATE, {"checked": now, "release": info})
    latest, current = parse_version(info.get("tag")), parse_version(VERSION)
    return info if latest and current and latest > current else None


def safe_extract(archive, target):
    """Extract a ZIP, refusing members that would land outside `target`."""
    target = Path(target).resolve()
    with zipfile.ZipFile(archive) as zf:
        for member in zf.namelist():
            dest = (target / member).resolve()
            if dest != target and target not in dest.parents:
                raise RuntimeError(f"Unsafe path in update archive: {member}")
        zf.extractall(target)


def install_update(info, run=subprocess.run):
    """Download the release ZIP, verify its SHA-256 and run its installer in update mode."""
    tag = info["tag"]
    name = f"AgentProjectLauncher-{tag}.zip"
    assets = info.get("assets", {})
    if name not in assets or "SHA256SUMS.txt" not in assets:
        raise RuntimeError(f"Release {tag} has no downloadable package. See {info['url']}")
    print(f"  Downloading {name}…")
    package = http_get(assets[name], timeout=60)
    sums = http_get(assets["SHA256SUMS.txt"], timeout=30).decode("utf-8", "replace")
    expected = next((line.split()[0].lower() for line in sums.splitlines()
                     if line.split()[1:] and line.split()[-1].lstrip("*") == name), None)
    if not expected or hashlib.sha256(package).hexdigest() != expected:
        raise RuntimeError("Checksum mismatch. The update was not installed.")
    print(paint("  ✓ Checksum verified", GREEN))
    with tempfile.TemporaryDirectory() as td:
        archive = Path(td) / name
        archive.write_bytes(package)
        safe_extract(archive, Path(td) / "src")
        installer = Path(td) / "src" / "install.py"
        if not installer.is_file():
            raise RuntimeError("The update package does not contain install.py.")
        code = run([sys.executable, str(installer), "--update"], cwd=str(installer.parent)).returncode
    if code:
        raise RuntimeError(f"The installer exited with code {code}.")


# ---------------------------------------------------------------- rendering

def compose(segs, width, bg=BG_BASE):
    """Join (text, fg[, bold[, bg]]) segments into exactly `width` cells."""
    out, left = [], width
    for seg in segs:
        if left <= 0:
            break
        text, fg = clean(seg[0]), seg[1]
        bold = len(seg) > 2 and seg[2]
        seg_bg = seg[3] if len(seg) > 3 and seg[3] else bg
        if not text:
            continue
        n = cells(text)
        if n > left:
            text, n = fit(text, left), left
        out.append(sgr(fg, seg_bg, bold) + text)
        left -= n
    out.append(sgr(LIGHT, bg) + " " * max(0, left))
    return "".join(out)


def bar(left, right, width, bg=BG_BASE):
    """A row with segments aligned left and right; the right side yields first."""
    rw = sum(cells(clean(s[0])) for s in right)
    if rw and rw + 4 <= width:
        return compose(left, width - rw - 2, bg) + compose([("  ", LIGHT)] + list(right), rw + 2, bg)
    return compose(left, width, bg)


def hint_lines(tokens, width, limit):
    """Pack key hints into at most `limit` lines."""
    lines, line, used = [], [("  ", MUTED)], 2
    for key, label in tokens:
        size = cells(key) + 1 + cells(label)
        if used > 2 and used + 3 + size > width:
            lines.append(line)
            line, used = [("  ", MUTED)], 2
        if used > 2:
            line.append(("   ", MUTED))
            used += 3
        line += [(key, ACCENT, True), (" " + label, MUTED)]
        used += size
    lines.append(line)
    return lines[:max(1, limit)]


def plan_columns(projects, avail, show_group):
    """Column widths (name, group, stack, branch) for the list; 0 hides a column."""
    def widest(get, lo, hi):
        return max(lo, min(hi, max([cells(clean(get(p))) for p in projects] or [lo])))
    gap = 2
    name = widest(lambda p: p.name, 8, 36)
    group = widest(lambda p: p.group, 5, 16) if show_group else 0
    git = widest(lambda p: p.git or "—", 6, 22)
    stack_max = widest(lambda p: p.stack, 5, 48)
    def rest(g, b):
        return avail - name - gap - (g + gap if g else 0) - (b + gap if b else 0)
    if rest(group, git) < 14:
        git = 0
    if rest(group, git) < 12:
        group = 0
    stack = rest(group, git)
    if stack < 8:
        name = max(6, name + stack - 8)
        stack = rest(group, git)
    return name, group, max(0, min(stack, stack_max)), git


class Launcher:
    def __init__(self):
        self.cfg = read_json(CONFIG,{})
        if not isinstance(self.cfg, dict) or not self.cfg.get("roots"):
            raise RuntimeError("No project folders configured. Run install.py.")
        self.fav = read_paths(FAV)
        self.hist = read_paths(HIST)
        self.query = ""
        self.searching = False
        self.view = 0
        self.index = 0
        self.status = ""
        self.error = False
        self.page = 10
        self.projects = []
        self.agent_id = self.cfg.get("defaultAgent","claude")
        self.update = None
        self.updated = False
        self.redraw = threading.Event()
        self.refresh()

    def watch_updates(self):
        """Check for a new release in the background; never block or fail the UI."""
        if not self.cfg.get("checkForUpdates", True):
            return
        def worker():
            with contextlib.suppress(Exception):
                self.update = check_update()
                if self.update:
                    self.redraw.set()
        threading.Thread(target=worker, daemon=True).start()

    def refresh(self):
        self.cfg = read_json(CONFIG,self.cfg)
        THEME["background"] = not self.cfg.get("useTerminalBackground", False)
        self.projects = discover(self.cfg,self.fav,self.hist)
        self.agents = available_agents(self.cfg)
        if self.agent_id not in self.agents and self.agent_id not in get_agents(self.cfg):
            self.agent_id = next(iter(self.agents),"claude")
        self.reindex()

    def reindex(self):
        self.fav_keys = {canonical(f) for f in self.fav}
        self.group_rank = {}
        for p in self.projects:
            self.group_rank.setdefault(p.group, len(self.group_rank))

    def is_fav(self, p):
        return (p.key or canonical(p.path)) in self.fav_keys

    def notify(self, message, error=False):
        self.status, self.error = message, error

    def filtered(self):
        terms = fold(self.query).split()
        items = [p for p in self.projects if all(t in p.search_text for t in terms)]
        rank = lambda p: self.group_rank.get(p.group, len(self.group_rank))
        if self.view == 1:
            return sorted((p for p in items if self.is_fav(p)), key=lambda p:(rank(p),p.name.casefold()))
        if self.view == 2:
            by_key = {p.key or canonical(p.path): p for p in items}
            return [by_key[k] for k in dict.fromkeys(canonical(h) for h in self.hist) if k in by_key]
        return sorted(items, key=lambda p:(rank(p),not self.is_fav(p),p.name.casefold()))

    def group_color(self, group):
        return GROUP_COLORS[self.group_rank.get(group, 0) % len(GROUP_COLORS)]

    def profile(self):
        return self.agents.get(self.agent_id) or get_agents(self.cfg).get(self.agent_id, AGENTS["claude"])

    def laragon_exe(self):
        laragon = self.cfg.get("laragon",{}).get("path")
        exe = expand(laragon)/"laragon.exe" if laragon else None
        return exe if WIN and exe and exe.is_file() else None

    # Layout, top to bottom: header, tabs, search, rule, column titles, list | details,
    # rule, key hints, status.
    def render(self, items):
        cols, lines = shutil.get_terminal_size((100,30))
        w, h = max(20, cols - 1), max(10, lines)
        profile = self.profile()
        installed = self.agent_id in self.agents
        selected = items[self.index] if items else None
        sectioned = self.view == 0
        wide = w >= 95
        if wide:
            # The list takes what its columns need; the details panel gets the rest, up to 90 cells.
            need = 6 + sum(x + 2 for x in plan_columns(self.projects, 10**4, not sectioned) if x) + 2
            left = max(56, min(need, w - 37))
            left += max(0, w - left - 3 - 90)
            right = w - left - 3
        else:
            left, right = w - 1, 0

        rows = []
        agent = [("Agent  ", MUTED), (profile["name"], LIGHT if installed else ROSE, True)]
        if not installed:
            agent.append(("  not found", ROSE))
        if self.update:
            agent = [("Update ", STAR), (self.update["tag"], STAR, True), (" · U", STAR), ("    ", MUTED)] + agent
        rows.append(bar([("  >_  ", ACCENT, True), ("AGENT PROJECT LAUNCHER", ACCENT, True)], agent + [("  ", MUTED)], w, BG_BAR))

        counts = [len(self.projects), sum(1 for p in self.projects if self.is_fav(p)),
                  len({canonical(x) for x in self.hist} & {p.key for p in self.projects})]
        tabs = [("  ", MUTED)]
        for i, label in enumerate(("All", "Favorites", "Recent")):
            active = i == self.view
            tabs.append((f" {label} ", SEL_FG if active else MUTED, active, BG_SEL if active else None))
            tabs.append((f"{counts[i]} ", ACCENT if active else DIM, False, BG_SEL if active else None))
            tabs.append(("  ", MUTED))
        shown = f"{len(items)} of {len(self.projects)} projects  " if self.query else ""
        rows.append(bar(tabs, [(shown, MUTED)], w))

        search = [("  /  ", ACCENT, True)]
        if self.query or self.searching:
            search.append((self.query, LIGHT))
            if self.searching:
                search.append(("▏", ACCENT))
        else:
            search.append(("Search by name, path, group, stack or branch", DIM))
        tip = "↵ done   Esc clear  " if self.searching else "Esc clear  " if self.query else "/ search  "
        rows.append(bar(search, [(tip, DIM)], w, BG_INPUT))

        rule = "─" * (left + 1) + ("┬" + "─" * (right + 1) if wide else "")
        rows.append(compose([(rule, DIM)], w))

        name_w, group_w, stack_w, git_w = plan_columns(self.projects, left - 6, not sectioned)
        def columns(name, group, stack, git, style):
            fg_name, fg_group, fg_stack, fg_git, bold = style
            segs = [(fit(name, name_w), fg_name, bold), ("  ", MUTED)]
            if group_w:
                segs += [(fit(group, group_w), fg_group), ("  ", MUTED)]
            segs.append((fit(stack, stack_w), fg_stack))
            if git_w:
                segs += [("  ", MUTED), (fit(git, git_w), fg_git)]
            return segs
        heads = columns("PROJECT", "GROUP", "STACK", "BRANCH", (MUTED, MUTED, MUTED, MUTED, True))
        head_row = compose([("     ", MUTED)] + heads, left + 1)
        if wide:
            head_row += compose([("│ ", DIM), ("DETAILS", MUTED, True)], right + 2)
        rows.append(head_row)

        footer_tokens = [("↑↓", "Move"), ("↵", "Launch"), ("/", "Search"), ("Tab", "View"), ("A", "Agent")]
        if not wide:
            footer_tokens += [("C", "Continue"), ("S", "Sessions"), ("P", "Plan"), ("F", "Favorite"),
                              ("V", "Code"), ("E", "Folder"), ("T", "Terminal"), ("O", "URL")]
        footer_tokens += [("N", "Add folder"), ("R", "Refresh"), ("G", "Settings")]
        if self.laragon_exe():
            footer_tokens.append(("L", "Laragon"))
        if self.update:
            footer_tokens.append(("U", "Update"))
        footer_tokens.append(("Esc", "Exit"))
        footer = hint_lines(footer_tokens, w, 3 if h >= 16 else 1)
        body = max(1, h - len(rows) - 2 - len(footer))
        self.page = body

        # List rows: ("head", group, count) or ("item", index).
        display = []
        for i, p in enumerate(items):
            if sectioned and (i == 0 or items[i - 1].group != p.group):
                display.append(("head", p.group, sum(1 for x in items if x.group == p.group)))
            display.append(("item", i))
        sel_row = next((r for r, d in enumerate(display) if d == ("item", self.index)), 0)
        pos = max(0, min(sel_row - body // 2, max(0, len(display) - body)))
        if pos and display[pos - 1][0] == "head" and sel_row - pos < body - 1:
            pos -= 1
        overflow = len(display) > body
        thumb = max(1, body * body // len(display)) if overflow else 0
        thumb_at = pos * (body - thumb) // max(1, len(display) - body) if overflow else 0

        empty = []
        if not items:
            if self.query:
                empty = [[("  No projects match ", MUTED), (f"“{self.query}”", LIGHT), (".", MUTED)], [("  Esc clears the search.", DIM)]]
            elif self.view == 1:
                empty = [[("  No favorites yet.", MUTED)], [("  Press F on a project to pin it here.", DIM)]]
            elif self.view == 2:
                empty = [[("  No recent sessions yet.", MUTED)], [("  Projects you launch appear here.", DIM)]]
            else:
                empty = [[("  No projects found.", MUTED)], [("  Press N to add a project or a folder of projects.", DIM)]]

        details = self.details(selected, right, installed) if wide else []
        for i in range(body):
            r = pos + i
            if empty:
                line = compose(empty[i] if i < len(empty) else [], left)
            elif r < len(display) and display[r][0] == "head":
                _, group, count = display[r]
                label = f" {group} "
                fill = max(0, left - 3 - cells(label) - len(str(count)))
                line = compose([("  ", MUTED), (label, self.group_color(group), True), (str(count), DIM),
                                (" " + "─" * fill, DIM)], left)
            elif r < len(display):
                j = display[r][1]
                p = items[j]
                sel = j == self.index
                bg = BG_SEL if sel else BG_BASE
                segs = [(" › " if sel else "   ", ACCENT, True), ("★ " if self.is_fav(p) else "  ", STAR)]
                segs += columns(p.name, p.group, p.stack, p.git or "—",
                                (SEL_FG if sel else LIGHT, self.group_color(p.group), STACK, GREEN if p.git else DIM, sel))
                line = compose(segs, left, bg)
            else:
                line = compose([], left)
            in_thumb = overflow and thumb_at <= i < thumb_at + thumb
            if wide:
                line += compose([(" ┃ " if in_thumb else " │ ", MUTED if in_thumb else DIM)], 3)
                line += compose(details[i] if i < len(details) else [], right)
            else:
                line += compose([("┃" if in_thumb else " ", MUTED)], 1)
            rows.append(line)

        rule = "─" * (left + 1) + ("┴" + "─" * (right + 1) if wide else "")
        rows.append(compose([(rule, DIM)], w))
        rows += [compose(line, w) for line in footer]
        if self.status:
            message = [("  " + self.status, ROSE if self.error else GREEN)]
        elif selected and not wide:
            message = [("  " + short_path(selected.path), GREEN)]
        else:
            message = [("  Ready to work.", GREEN)]
        rows.append(bar(message, [(f"{platform.system()}  ·  v{VERSION}  ", DIM)], w))

        fill = sgr() + ESC + "K"
        sys.stdout.write(ESC + "H" + (fill + "\r\n").join(r for r in rows[:h]) + fill + ESC + "J")
        sys.stdout.flush()

    def details(self, p, width, installed):
        if not p:
            return []
        lw = 9
        out = [[(p.name, ACCENT, True)]]
        meta = [(p.group, self.group_color(p.group), True)]
        if self.is_fav(p):
            meta += [("  ·  ", DIM), ("★ Favorite", STAR)]
        out += [meta, []]
        def field_(label, chunks, fg):
            for k, chunk in enumerate(chunks):
                out.append([(fit(label if k == 0 else "", lw), MUTED), (chunk, fg)])
        vw = max(1, width - lw)
        field_("Stack", wrap_words(p.stack, vw), STACK)
        field_("Branch", [p.git or "No repository"], GREEN if p.git else DIM)
        field_("Path", wrap_path(short_path(p.path), vw), LIGHT)
        field_("URLs", [c for u in p.urls for c in wrap_path(u, vw)] or ["None detected"], LIGHT if p.urls else DIM)
        out += [[], [("ACTIONS", MUTED, True)]]
        profile = self.profile()
        actions = [("↵", "New session", installed), ("C", "Continue", installed and "continue" in profile),
                   ("S", "Sessions", installed and "resume" in profile), ("P", "Plan", installed and "plan" in profile),
                   ("V", "VS Code", True), ("F", "Unfavorite" if self.is_fav(p) else "Favorite", True),
                   ("E", "Folder", True), ("T", "Terminal", True), ("O", "Open URL", bool(p.urls))]
        per_row = 2 if width >= 30 else 1
        cell_w = min(24, width // per_row)
        for i in range(0, len(actions), per_row):
            line = []
            for key, label, ok in actions[i:i + per_row]:
                line += [(fit(key, 3), ACCENT if ok else DIM, ok), (fit(label, cell_w - 3), LIGHT if ok else DIM)]
            out.append(line)
        return out

    def outside(self,fn):
        leave_screen()
        try:
            fn()
        except Exception as e:
            self.notify(str(e), True)
            print(f"Error: {e}")
            input("Enter to return…")
        finally:
            enter_screen()

    def cycle_agent(self):
        keys=list(self.agents)
        if not keys:
            self.notify("No supported agent executable detected in PATH.", True)
            return
        self.agent_id=keys[(keys.index(self.agent_id)+1)%len(keys)] if self.agent_id in keys else keys[0]
        self.cfg["defaultAgent"]=self.agent_id
        save_json(CONFIG,self.cfg)
        self.notify("Agent: "+self.agents[self.agent_id]["name"])

    def launch_agent(self,p,mode):
        profile=self.agents.get(self.agent_id)
        if not profile:
            self.notify("Selected agent not installed. Press A to select an available agent.", True)
            return
        args=agent_args(profile,mode)
        self.hist=[str(p.path)]+[h for h in self.hist if canonical(h)!=canonical(p.path)][:14]
        save_json(HIST,self.hist)
        def run():
            code=launch_command(profile["command"],args,p.path)
            if code:
                input(f"Agent exited with code {code}. Enter to return…")
        self.outside(run)

    def add_folder(self):
        """Add a project, or a container whose child folders are projects, and save it."""
        added = {}
        def run():
            print(paint("\n  >_  ADD A FOLDER", "1;"+ACCENT))
            value=choose_folder()
            if not value:
                value=input("  Folder path (Enter cancels): ").strip().strip('"')
            if not value:
                return
            p=expand(value)
            if not p.is_dir():
                raise RuntimeError("Folder does not exist.")
            roots=self.cfg.setdefault("roots",[])
            if any(canonical(expand(r["path"]))==canonical(p) for r in roots):
                added["path"]=p
                added["note"]="Folder already configured."
                return
            suggestion=suggest_mode(p)
            print(f"  {p}")
            print("  [1] Container  list every project in its child folders")
            print("  [2] Project    open this folder as one project")
            default="1" if suggestion=="children" else "2"
            answer=input(f"  Option [{default}]: ").strip() or default
            if answer not in ("1","2"):
                return
            mode="children" if answer=="1" else "project"
            fallback=p.name.upper() if mode=="children" else (expand(p.parent).name.upper() or "PROJECTS")
            label=input(f"  Group label [{fallback}]: ").strip() or fallback
            roots.append({"name":label,"path":str(p),"mode":mode})
            save_json(CONFIG,self.cfg)
            added["path"]=p
            added["mode"]=mode
        self.outside(run)
        if not added:
            return
        self.refresh()
        self.view=0
        self.query=""
        items=self.filtered()
        key=canonical(added["path"])
        if added.get("mode")=="children":
            found=[i for i,x in enumerate(items) if os.path.dirname(x.key)==key]
            self.index=found[0] if found else 0
            self.notify(f"Added {len(found)} project{'s' if len(found)!=1 else ''} from {added['path'].name}.")
        else:
            self.index=next((i for i,x in enumerate(items) if x.key==key),0)
            self.notify(added.get("note") or f"Added {added['path'].name}.")

    def open_url(self,p):
        if not p.urls:
            self.notify("No configured virtual hosts detected.", True)
            return
        def run():
            for i,url in enumerate(p.urls,1):
                print(f"[{i}] {url}")
            value=input("URL (Enter cancels): ")
            if not value.isdigit() or not 1<=int(value)<=len(p.urls):
                return
            url=p.urls[int(value)-1]
            if not re.search(r"\.test(?::\d+)?$",url,re.I):
                if input("This domain may resolve outside your machine. Type YES to open: ")!="YES":
                    return
            webbrowser.open(url)
        self.outside(run)

    def apply_update(self):
        info = self.update
        if not info:
            try:
                info = check_update(force=True)
            except Exception as e:
                self.notify(f"Could not check for updates: {e}", True)
                return
            if not info:
                self.notify(f"You have the latest version (v{VERSION}).")
                return
            self.update = info
        def run():
            print(paint(f"\n  >_  UPDATE  v{VERSION} → {info['tag']}", "1;"+ACCENT))
            print(f"  Release notes: {info['url']}")
            print("  Your folders, favorites, history and settings are kept, with a backup.")
            if input("  Download and install now? [y/N]: ").strip().lower() != "y":
                return
            install_update(info)
            self.updated = True
            input("  Update installed. Press Enter, then open the launcher again…")
        self.outside(run)

    def move(self, k, count):
        target = {"UP":self.index-1,"DOWN":self.index+1,"PGUP":self.index-self.page,
                  "PGDN":self.index+self.page,"HOME":0,"END":count-1}[k]
        self.index = max(0, min(target, count-1))

    def run(self):
        with screen():
            while True:
                items=self.filtered()
                self.index=max(0,min(self.index,len(items)-1))
                size=shutil.get_terminal_size((100,30))
                self.render(items)
                k=keypress(lambda:shutil.get_terminal_size((100,30))!=size or self.redraw.is_set())
                self.redraw.clear()
                if k=="RESIZE":
                    continue
                self.notify("")
                if self.searching:
                    if k=="ENTER":
                        self.searching=False
                    elif k=="ESC":
                        self.searching=False
                        self.query=""
                        self.index=0
                    elif k=="BACK":
                        self.query=self.query[:-1]
                        self.index=0
                    elif k in ("UP","DOWN","PGUP","PGDN","HOME","END"):
                        self.move(k,len(items))
                    elif len(k)==1 and k.isprintable():
                        self.query+=k
                        self.index=0
                    continue
                p=items[self.index] if items else None
                try:
                    if k=="ESC":
                        if self.query:
                            self.query=""
                            self.index=0
                        else:
                            break
                    elif k in ("UP","DOWN","PGUP","PGDN","HOME","END"):
                        self.move(k,len(items))
                    elif k=="TAB":
                        self.view=(self.view+1)%3
                        self.index=0
                    elif k=="/":
                        self.searching=True
                    elif k.lower()=="r":
                        self.refresh()
                        self.notify("Projects refreshed.")
                    elif k.lower()=="a":
                        self.cycle_agent()
                    elif k.lower()=="g":
                        edit_file(CONFIG)
                    elif k.lower()=="n":
                        self.add_folder()
                    elif k.lower()=="u":
                        self.apply_update()
                        if self.updated:
                            break
                    elif k.lower()=="l":
                        exe=self.laragon_exe()
                        if not exe:
                            self.notify("Laragon is not configured on this machine.", True)
                        else:
                            os.startfile(str(exe))
                    elif p:
                        if k=="ENTER":
                            self.launch_agent(p,"new")
                        elif k.lower() in ("c","s","p"):
                            self.launch_agent(p,{"c":"continue","s":"resume","p":"plan"}[k.lower()])
                        elif k.lower()=="f":
                            self.fav=[f for f in self.fav if canonical(f)!=p.key] if self.is_fav(p) else self.fav+[str(p.path)]
                            save_json(FAV,self.fav)
                            self.reindex()
                            self.notify(("Added to" if self.is_fav(p) else "Removed from")+" favorites.")
                        elif k.lower()=="v":
                            launch_command("code",[p.path],wait=False)
                        elif k.lower()=="e":
                            open_folder(p.path)
                        elif k.lower()=="t":
                            self.outside(lambda:shell_here(p.path))
                        elif k.lower()=="o":
                            self.open_url(p)
                except Exception as e:
                    self.notify(str(e), True)


def main():
    parser=argparse.ArgumentParser(description="Agent Project Launcher")
    parser.add_argument("--list",action="store_true",help="List projects without the interactive UI.")
    parser.add_argument("--version",action="version",version=f"Agent Project Launcher {VERSION}")
    parser.add_argument("--check-update",action="store_true",help="Check GitHub for a newer release and exit.")
    args=parser.parse_args()
    try:
        if args.check_update:
            info=check_update(force=True)
            print(f"Update available: {info['tag']} (installed v{VERSION}). {info['url']}" if info
                  else f"Agent Project Launcher v{VERSION} is up to date.")
            return 0
        app=Launcher()
        if args.list:
            for p in app.filtered():
                print(f"{p.group}\t{p.name}\t{p.stack}\t{p.path}")
        elif not sys.stdin.isatty() or not sys.stdout.isatty():
            raise RuntimeError("Open the launcher in an interactive terminal.")
        else:
            app.watch_updates()
            app.run()
            if app.updated:
                print("Agent Project Launcher was updated. Open it again to use the new version.")
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Agent Project Launcher: {e}",file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
