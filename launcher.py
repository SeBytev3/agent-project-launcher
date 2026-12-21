#!/usr/bin/env python3
"""Agent Project Launcher — portable, dependency-free project launcher."""
import argparse
import contextlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import textwrap
import unicodedata
import webbrowser
from dataclasses import dataclass

HOME = Path.home()
BASE = HOME / ".agent-project-launcher"
CONFIG = BASE / "config.json"
FAV = BASE / "favorites.json"
HIST = BASE / "history.json"
WIN = os.name == "nt"
MAC = sys.platform == "darwin"
ESC = "\x1b["
RESET = ESC + "0m"
ORANGE = "38;2;61;198;184"
MUTED = "38;2;150;150;160"
LIGHT = "38;2;237;235;232"
GREEN = "38;2;130;201;156"
SELECTED = "1;38;2;209;248;239;48;2;22;57;61"
EXCLUDED = {"node_modules", "vendor", ".git", ".idea", ".vscode", "__pycache__"}


def paint(s, style=LIGHT):
    return ESC + style + "m" + s + RESET


def clean(s):
    return "".join(c if c.isprintable() else " " for c in str(s))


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
    if not s:
        return [""]
    out, line = [], ""
    for c in s:
        if cells(line + c) > width and line:
            out.append(line)
            line = ""
        line += c
    return out + [line]


def read_json(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8-sig"))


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
    v = read_json(path, [])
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
            except (OSError, ValueError, AttributeError, TypeError):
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

    @property
    def name(self):
        return self.path.name or str(self.path)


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
    return Project(path, group, tags(path), branch(path), sorted(urls,key=lambda u:(not u.startswith("https:"),u)))


def discover(cfg, favorites, history):
    hosts = configured_hosts(cfg)
    result, seen = [], set()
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
                result.append(make_project(child,root.get("name") or path.name,hosts))
                seen.add(key)
    for name in favorites + history:
        p = expand(name)
        if p.is_dir() and canonical(p) not in seen:
            result.append(make_project(p,"EXTERNAL",hosts))
            seen.add(canonical(p))
    return result


def enable_vt():
    if WIN:
        import ctypes
        k = ctypes.windll.kernel32
        handle = k.GetStdHandle(-11)
        mode = ctypes.c_uint()
        if k.GetConsoleMode(handle, ctypes.byref(mode)):
            k.SetConsoleMode(handle, mode.value | 4)


@contextlib.contextmanager
def screen():
    enable_vt()
    sys.stdout.write(ESC+"?1049h"+ESC+"?25l"+ESC+"2J")
    sys.stdout.flush()
    try:
        yield
    finally:
        sys.stdout.write(RESET+ESC+"?25h"+ESC+"?1049l")
        sys.stdout.flush()


def keypress():
    if WIN:
        import msvcrt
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
            name = filedialog.askdirectory(title="Select a project folder", initialdir=str(HOME))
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


def shell_here(path):
    if WIN and shutil.which("wt"):
        launch_command("wt",["-w","new","new-tab","-d",path],wait=False)
    else:
        shell = os.environ.get("SHELL") or ("powershell" if WIN else "sh")
        subprocess.run([shell],cwd=path)


class Launcher:
    def __init__(self):
        self.cfg = read_json(CONFIG,{})
        if not self.cfg.get("roots"):
            raise RuntimeError("No project folders configured. Run install.py.")
        self.fav = read_paths(FAV)
        self.hist = read_paths(HIST)
        self.query = ""
        self.searching = False
        self.view = 0
        self.index = 0
        self.status = ""
        self.projects = []
        self.agent_id = self.cfg.get("defaultAgent","claude")
        self.refresh()

    def refresh(self):
        self.cfg = read_json(CONFIG,self.cfg)
        self.projects = discover(self.cfg,self.fav,self.hist)
        self.agents = available_agents(self.cfg)
        if self.agent_id not in self.agents and self.agent_id not in get_agents(self.cfg):
            self.agent_id = next(iter(self.agents),"claude")

    def filtered(self):
        q = self.query.casefold()
        items = [p for p in self.projects if q in (p.name+" "+str(p.path)+" "+p.group+" "+p.stack).casefold()]
        if self.view == 1:
            items = [p for p in items if contains(self.fav,p.path)]
        if self.view == 2:
            return [p for h in self.hist for p in items if canonical(h)==canonical(p.path)]
        return sorted(items,key=lambda p:(not contains(self.fav,p.path),p.group.casefold(),p.name.casefold()))

    def render(self,items):
        w,h = shutil.get_terminal_size((100,30))
        w = max(1,w-1)
        h = max(1,h-1)
        name = ["All","Favorites","Recent"][self.view]
        rows = [paint(fit("  >_  AGENT PROJECT LAUNCHER",w), "1;"+ORANGE),
                paint(fit(f"     {name}  /  {len(items)} of {len(self.projects)} projects   ·   {platform.system()}",w),MUTED),
                paint(fit("  / Search: "+self.query+("▏" if self.searching else "")+"   |   Agent: "+get_agents(self.cfg).get(self.agent_id,AGENTS["claude"])["name"],w),"48;2;24;39;46;"+LIGHT),
                paint("─"*w,MUTED)]
        body=max(1,h-9)
        wide=w>=96
        left=int(w*.52) if wide else w
        right=w-left-3
        pos=max(0,min(self.index-body//2,max(0,len(items)-body)))
        selected=items[self.index] if items else None
        details=[]
        if selected:
            for line in [selected.name,selected.group,"", "TECH STACK",selected.stack,"GIT",selected.git or "No repository detected","PATH",str(selected.path),"VIRTUAL HOSTS",*(selected.urls or ["None detected"]),"","↵ New session  ·  C Continue  ·  S Sessions","P Planning  ·  V VS Code  ·  F Favorite","E Folder  ·  T Terminal  ·  O URL"]:
                details.extend(wrap_cells(line,max(1,right)))
        else:
            details=["No results"]
        for i in range(body):
            j=pos+i
            if j<len(items):
                p=items[j]
                star="★" if contains(self.fav,p.path) else " "
                label=f"{'›' if j==self.index else ' '} {star} {p.name}  [{p.group}] · {p.stack}"
                line=paint(fit(label,left),SELECTED if j==self.index else LIGHT)
            else:
                line=" "*left
            if wide:
                d=details[i] if i<len(details) else ""
                line+=paint(" │ ",MUTED)+paint(fit(d,right),"1;"+ORANGE if i==0 or d in ("TECH STACK","GIT","PATH","VIRTUAL HOSTS") else LIGHT)
            rows.append(line)
        rows.extend([paint("─"*w,MUTED),
                     paint(fit("  ↑↓ Navigate   ↵ Launch   A Agent   C Continue   S Sessions   P Plan   F Favorite",w),LIGHT),
                     paint(fit("  / Search   Tab View   V Code   E Folder   T Terminal   O URL",w),LIGHT),
                     paint(fit("  N Add folder   R Refresh   G Settings   L Laragon   Esc Exit",w),MUTED),
                     paint(fit("  "+(self.status or (str(selected.path) if selected and not wide else "Ready to work.")),w),GREEN)])
        sys.stdout.write(ESC+"H"+ESC+"2J"+"\r\n".join(rows[:h]))
        sys.stdout.flush()

    def outside(self,fn):
        sys.stdout.write(RESET+ESC+"?25h"+ESC+"?1049l")
        sys.stdout.flush()
        try:
            fn()
        except Exception as e:
            self.status=str(e)
            print(f"Error: {e}")
            input("Enter to return…")
        finally:
            sys.stdout.write(ESC+"?1049h"+ESC+"?25l"+ESC+"2J")
            sys.stdout.flush()

    def cycle_agent(self):
        keys=list(self.agents)
        if not keys:
            self.status="No supported agent executable detected in PATH."
            return
        self.agent_id=keys[(keys.index(self.agent_id)+1)%len(keys)] if self.agent_id in keys else keys[0]
        self.cfg["defaultAgent"]=self.agent_id
        save_json(CONFIG,self.cfg)
        self.status="Agent: "+self.agents[self.agent_id]["name"]

    def launch_agent(self,p,mode):
        profile=self.agents.get(self.agent_id)
        if not profile:
            self.status="Selected agent not installed. Press A to select an available agent."
            return
        args=agent_args(profile,mode)
        self.hist=[str(p.path)]+[h for h in self.hist if canonical(h)!=canonical(p.path)][:14]
        save_json(HIST,self.hist)
        def run():
            code=launch_command(profile["command"],args,p.path)
            if code:
                input(f"Agent exited with code {code}. Enter to return…")
        self.outside(run)

    def add_external(self):
        def run():
            value=choose_folder()
            if not value:
                value=input("Project path (Enter cancels): ").strip().strip('"')
            if not value:
                return
            p=expand(value)
            if not p.is_dir():
                raise RuntimeError("Folder does not exist.")
            if not any(canonical(x.path)==canonical(p) for x in self.projects):
                self.projects.append(make_project(p,"EXTERNAL",configured_hosts(self.cfg)))
            self.view=0
            self.query=""
            self.index=next(i for i,x in enumerate(self.filtered()) if canonical(x.path)==canonical(p))
        self.outside(run)

    def open_url(self,p):
        if not p.urls:
            self.status="No configured virtual hosts detected."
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

    def run(self):
        with screen():
            while True:
                items=self.filtered()
                self.index=max(0,min(self.index,len(items)-1))
                self.render(items)
                k=keypress()
                self.status=""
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
                    elif len(k)==1 and k.isprintable():
                        self.query+=k
                        self.index=0
                    continue
                p=items[self.index] if items else None
                step=max(1,shutil.get_terminal_size((100,30)).lines-10)
                try:
                    if k=="ESC":
                        if self.query:
                            self.query=""
                            self.index=0
                        else:
                            break
                    elif k in ("UP","DOWN","PGUP","PGDN","HOME","END"):
                        self.index={"UP":self.index-1,"DOWN":self.index+1,"PGUP":self.index-step,"PGDN":self.index+step,"HOME":0,"END":len(items)-1}[k]
                    elif k=="TAB":
                        self.view=(self.view+1)%3
                        self.index=0
                    elif k=="/":
                        self.searching=True
                    elif k.lower()=="r":
                        self.refresh()
                        self.status="Projects refreshed."
                    elif k.lower()=="a":
                        self.cycle_agent()
                    elif k.lower()=="g":
                        launch_command("code",[CONFIG],wait=False)
                    elif k.lower()=="n":
                        self.add_external()
                    elif k.lower()=="l":
                        laragon=self.cfg.get("laragon",{}).get("path")
                        if not WIN or not laragon or not (expand(laragon)/"laragon.exe").is_file():
                            self.status="Laragon is not configured on this machine."
                        else:
                            os.startfile(str(expand(laragon)/"laragon.exe"))
                    elif p:
                        if k=="ENTER":
                            self.launch_agent(p,"new")
                        elif k.lower() in ("c","s","p"):
                            self.launch_agent(p,{"c":"continue","s":"resume","p":"plan"}[k.lower()])
                        elif k.lower()=="f":
                            self.fav=[f for f in self.fav if canonical(f)!=canonical(p.path)] if contains(self.fav,p.path) else self.fav+[str(p.path)]
                            save_json(FAV,self.fav)
                            self.status="Favorites updated."
                        elif k.lower()=="v":
                            launch_command("code",[p.path],wait=False)
                        elif k.lower()=="e":
                            open_folder(p.path)
                        elif k.lower()=="t":
                            self.outside(lambda:shell_here(p.path))
                        elif k.lower()=="o":
                            self.open_url(p)
                except Exception as e:
                    self.status=str(e)


def main():
    parser=argparse.ArgumentParser(description="Agent Project Launcher")
    parser.add_argument("--list",action="store_true",help="List projects without the interactive UI.")
    args=parser.parse_args()
    try:
        app=Launcher()
        if args.list:
            for p in app.filtered():
                print(f"{p.group}\t{p.name}\t{p.stack}\t{p.path}")
        elif not sys.stdin.isatty() or not sys.stdout.isatty():
            raise RuntimeError("Open the launcher in an interactive terminal.")
        else:
            app.run()
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Agent Project Launcher: {e}",file=sys.stderr)
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
