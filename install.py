#!/usr/bin/env python3
"""Interactive installer for Windows, macOS and Linux."""
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
import shlex
import argparse
from launcher import (VERSION,BASE,CONFIG,FAV,HIST,HOME,WIN,MAC,ACCENT,MUTED,GREEN,
                             paint,enable_vt,read_json,save_json,expand,canonical,choose_folder,available_agents,get_agents,suggest_mode)

SOURCE = Path(__file__).resolve().parent / "launcher.py"
APP = BASE / "launcher.py"
SCRIPT = Path(__file__).resolve()


def add_root(roots, path):
    p=expand(path.strip().strip('"'))
    if not p.is_dir():
        print("Folder does not exist.")
        return
    if any(canonical(expand(x["path"]))==canonical(p) for x in roots):
        print("Folder already included.")
        return
    print("  [1] Container: discover projects in its immediate children")
    print("  [2] Project: add this folder as one project")
    default="2" if suggest_mode(p)=="project" else "1"
    mode="project" if (input(f"  Option [{default}]: ").strip() or default)=="2" else "children"
    label=input(f"  Group label [{p.name.upper()}]: ").strip() or p.name.upper()
    roots.append({"name":label,"path":str(p),"mode":mode})


def edit_roots(existing):
    roots=[dict(x) for x in existing]
    while True:
        print("\n"+paint("  >_  PROJECT FOLDERS",ACCENT))
        print(paint("  Choose the directories Agent Project Launcher should scan.",MUTED))
        for i,x in enumerate(roots,1):
            p=expand(x["path"])
            status="" if p.is_dir() else " [not available]"
            mode="project" if x.get("mode")=="project" else "child folders"
            print(f"  {i:02}  {x.get('name','')}  ·  {p} ({mode}){status}")
        if not roots:
            print("  No folders selected.")
        print("\n  [A] Add path   [G] Choose folder visually")
        print("  [X] Remove path    [Enter] Confirm   [Q] Cancel")
        action=input("  Selection: ").strip().lower()
        if action=="q":
            return None
        if action=="a":
            path=input("  Path (Enter cancels): ").strip()
            if path:
                add_root(roots,path)
        elif action=="g":
            path=choose_folder()
            if not path:
                print("  Folder picker unavailable or cancelled.")
                path=input("  Manual path (Enter cancels): ").strip()
            if path:
                add_root(roots,path)
        elif action=="x":
            n=input("  Number to remove: ").strip()
            if n.isdigit() and 1<=int(n)<=len(roots):
                roots.pop(int(n)-1)
        elif not action:
            if any(expand(x["path"]).is_dir() for x in roots):
                return roots
            print("  Select at least one existing folder.")


def windows_shortcut(backup):
    ps=shutil.which("pwsh") or shutil.which("powershell.exe")
    if not ps:
        print("  PowerShell not found; use the manual command.")
        return
    # Pass all dynamic values in environment variables (no interpolated PowerShell).
    env=dict(os.environ, CP_PY=sys.executable,CP_APP=str(APP),CP_HOME=str(HOME),CP_BACKUP=str(backup),CP_ICON=str(BASE/"launcher.ico"))
    cmd=r"""
$ErrorActionPreference='Stop'
$desktop=[Environment]::GetFolderPath('Desktop')
$link=Join-Path $desktop 'Agent Project Launcher.lnk'
if(Test-Path -LiteralPath $link){Copy-Item -LiteralPath $link -Destination $env:CP_BACKUP}
$s=(New-Object -ComObject WScript.Shell).CreateShortcut($link)
$wt=Get-Command wt.exe -ErrorAction SilentlyContinue
if($wt){
    $s.TargetPath=$wt.Source
    $s.Arguments='-w new new-tab --title "Agent Project Launcher" "'+$env:CP_PY+'" "'+$env:CP_APP+'"'
}else{
    $s.TargetPath=$env:CP_PY
    $s.Arguments='"'+$env:CP_APP+'"'
}
$s.WorkingDirectory=$env:CP_HOME
if(Test-Path -LiteralPath $env:CP_ICON){$s.IconLocation=$env:CP_ICON+',0'}
$s.Description='Agent Project Launcher - multi-platform launcher'
$s.Save()
"""
    subprocess.run([ps,"-NoProfile","-Command",cmd],env=env,check=True)


def unix_command(backup):
    dest=HOME/".local/bin/agent-project-launcher"
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists():
        shutil.copy2(dest,backup/"agent-project-launcher")
    content="#!/bin/sh\nexec "+shlex.quote(sys.executable)+" "+shlex.quote(str(APP))+' "$@"\n'
    dest.write_text(content,encoding="utf-8")
    dest.chmod(0o755)
    if MAC and (HOME/"Desktop").is_dir():
        desktop=HOME/"Desktop/Agent Project Launcher.command"
        if desktop.exists():
            shutil.copy2(desktop,backup/desktop.name)
        desktop.write_text(content,encoding="utf-8")
        desktop.chmod(0o755)
    return str(dest)


if __name__=="__main__":
    enable_vt()
    if sys.version_info < (3, 9):
        sys.exit("Python 3.9 or newer is required.")
    print(paint("\n  >_  AGENT PROJECT LAUNCHER", "1;"+ACCENT))
    print(paint("  Custom installation · Windows / macOS / Linux",MUTED))
    try:
        old=read_json(CONFIG,{})
        if not isinstance(old,dict):
            raise ValueError("config.json no contiene un objeto.")
        parser=argparse.ArgumentParser(description="Install Agent Project Launcher")
        parser.add_argument("--root",action="append",default=[],help="Container whose immediate children are projects (repeatable)")
        parser.add_argument("--project",action="append",default=[],help="Individual project path (repeatable)")
        parser.add_argument("--agent",help="Default agent ID (claude, codex, antigravity or configured custom profile)")
        parser.add_argument("--laragon",help="Optional Laragon installation directory")
        parser.add_argument("--update",action="store_true",help="Reinstall over an existing installation, keeping its configuration")
        args=parser.parse_args()
        if args.update and not old.get("roots"):
            raise ValueError("No existing installation to update. Run the installer without --update.")
        legacy=HOME/".claude-launcher"
        imported=False
        if not CONFIG.exists() and (legacy/"config.json").is_file() and not (args.root or args.project or args.update):
            if input("Import settings from the previous Claude Projects installation? [y/N]: ").strip().lower()=="y":
                old=read_json(legacy/"config.json",{})
                imported=True
        if args.update:
            roots=old["roots"]
        elif args.root or args.project:
            roots=[]
            for values,mode in ((args.root,"children"),(args.project,"project")):
                for value in values:
                    p=expand(value)
                    if not p.is_dir():
                        raise ValueError(f"Folder does not exist: {p}")
                    if not any(canonical(expand(x["path"]))==canonical(p) for x in roots):
                        roots.append({"name":p.name or str(p),"path":str(p),"mode":mode})
        else:
            roots=edit_roots(old.get("roots",[]))
        if roots is None:
            sys.exit("Installation cancelled. No files changed.")
        cfg=dict(old)
        cfg.update({"name":"Agent Project Launcher","version":VERSION,"roots":roots})
        if args.agent:
            if args.agent not in get_agents(cfg):
                raise ValueError(f"Unknown agent: {args.agent}")
            cfg["defaultAgent"]=args.agent
        elif not cfg.get("defaultAgent"):
            cfg["defaultAgent"]="claude"
        if args.laragon:
            p=expand(args.laragon)
            if not p.is_dir():
                raise ValueError(f"Laragon directory does not exist: {p}")
            cfg["laragon"]={"path":str(p)}
        if not (args.root or args.project or args.agent or args.update):
            detected=available_agents(cfg)
            if detected:
                print("\n  Available agents:")
                for i,(key,profile) in enumerate(detected.items(),1):
                    print(f"  [{i}] {profile['name']}")
                answer=input("  Choose default agent (Enter keeps current/default): ").strip()
                if answer.isdigit() and 1<=int(answer)<=len(detected):
                    cfg["defaultAgent"]=list(detected)[int(answer)-1]
        BASE.mkdir(parents=True,exist_ok=True)
        backup=BASE/("backup-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
        backup.mkdir()
        for p in (CONFIG,FAV,HIST,APP,BASE/"launcher.ps1",BASE/"launcher.ico"):
            if p.is_file():
                shutil.copy2(p,backup/p.name)
        # Copy only after validation; keep v3 PowerShell launcher intact.
        compile(SOURCE.read_text(encoding="utf-8"),str(SOURCE),"exec")
        if SOURCE.resolve()!=APP.resolve():
            shutil.copy2(SOURCE,APP)
        icon=SOURCE.parent/"assets"/"launcher.ico"
        if icon.is_file():
            shutil.copy2(icon,BASE/"launcher.ico")
        if imported:
            for name in ("favorites.json","history.json"):
                if (legacy/name).is_file() and not (BASE/name).exists():
                    shutil.copy2(legacy/name,BASE/name)
        save_json(CONFIG,cfg)
        print(paint(f"\n  ✓ {'Updated to' if args.update else 'Installation complete'} v{VERSION}",GREEN))
        print("  Backup:",backup)
        if WIN:
            try:
                windows_shortcut(backup)
                print("  Shortcut created: Agent Project Launcher")
            except Exception as e:
                print("  Could not create shortcut:",e)
            print(f'  Manual command: & "{sys.executable}" "{APP}"')
        else:
            try:
                command=unix_command(backup)
                print("  Run:",command)
                if str(HOME/".local/bin") in os.environ.get("PATH","").split(os.pathsep):
                    print("  Or simply: agent-project-launcher")
            except Exception as e:
                print("  Could not create command:",e)
                print("  Run:",shlex.quote(sys.executable),shlex.quote(str(APP)))
        detected=available_agents(cfg)
        print("  Detected agents:",", ".join(x["name"] for x in detected.values()) or "none — install an agent separately")
        if cfg["defaultAgent"] not in detected:
            print("  Default agent not found in PATH. Press A in the launcher to choose an installed agent.")
        print("  Edit your configuration in VS Code: code",CONFIG)
    except KeyboardInterrupt:
        sys.exit("\nInstallation interrupted.")
    except Exception as e:
        sys.exit(f"Installation error: {e}")
