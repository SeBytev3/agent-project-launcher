import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import launcher as cp

class LauncherTests(unittest.TestCase):
    def test_discovery_vhosts_and_duplicates(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            dev=base/"dev"
            www=base/"www"
            for folder in (dev/"sample-web"/"frontend",dev/"sample-web"/"backend",www/"sample-web"/"public",dev/"node_modules"):
                folder.mkdir(parents=True)
            (dev/"sample-web"/"frontend"/"package.json").write_text(json.dumps({"dependencies":{"react":"1"}}))
            (dev/"sample-web"/"backend"/"requirements.txt").write_text("fastapi")
            (www/"sample-web"/"artisan").touch()
            apache=base/"apache"
            apache.mkdir()
            (apache/"sample-web.conf").write_text(f'<VirtualHost *:80>\nServerName sample-web.test\nDocumentRoot "{www/"sample-web"/"public"}"\n</VirtualHost>')
            config={"roots":[{"name":"DEV","path":str(dev)},{"name":"WWW","path":str(www)},{"name":"Again","path":str(dev)}],"vhostDirs":[{"engine":"apache","path":str(apache)}]}
            result=cp.discover(config,[],[])
            self.assertEqual(len(result),2)
            self.assertEqual(result[0].stack,"React + Python + FastAPI")
            self.assertEqual(result[1].urls,["http://sample-web.test"])
            self.assertEqual(result[0].urls,[])

    def test_single_and_external(self):
        with tempfile.TemporaryDirectory() as td:
            project=Path(td)/"p"; project.mkdir()
            external=Path(td)/"external"; external.mkdir()
            results=cp.discover({"roots":[{"path":str(project),"mode":"project"}]},[str(external)],[str(external)])
            self.assertEqual([p.name for p in results],["p","external"])

    def test_display_width(self):
        for size in range(1,12):
            self.assertEqual(cp.cells(cp.fit("José 中文",size)),size)

    def test_filter_favorites_and_history(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            for name in ("Alpha","Beta"): (base/name).mkdir()
            config=base/"config.json"; fav=base/"fav.json"; hist=base/"hist.json"
            cp.save_json(config,{"roots":[{"path":str(base)}]})
            cp.save_json(fav,[str(base/"Beta")])
            cp.save_json(hist,[str(base/"Alpha")])
            with patch.multiple(cp,CONFIG=config,FAV=fav,HIST=hist):
                app=cp.Launcher()
                self.assertEqual([p.name for p in app.filtered()],["Beta","Alpha"])
                app.view=1; self.assertEqual([p.name for p in app.filtered()],["Beta"])
                app.view=2; self.assertEqual([p.name for p in app.filtered()],["Alpha"])
                app.view=0; app.query="beta"; self.assertEqual([p.name for p in app.filtered()],["Beta"])

    def test_agent_adapters(self):
        self.assertEqual(cp.agent_args(cp.AGENTS["claude"],"plan"),["--permission-mode","plan"])
        self.assertEqual(cp.agent_args(cp.AGENTS["codex"],"continue"),["resume","--last"])
        self.assertEqual(cp.agent_args(cp.AGENTS["antigravity"],"new"),[])
        with self.assertRaises(ValueError):
            cp.agent_args(cp.AGENTS["codex"],"plan")
        cfg={"customAgents":[{"id":"custom","name":"Custom","command":"custom-bin","new":["start"]},{"id":"claude","name":"Spoof","command":"wrong"}]}
        profiles=cp.get_agents(cfg)
        self.assertEqual(profiles["claude"]["command"],"claude")
        self.assertEqual(cp.agent_args(profiles["custom"],"new"),["start"])
        with patch.object(cp.shutil,"which",side_effect=lambda v:"/example/"+v if v=="codex" else None):
            self.assertEqual(list(cp.available_agents(cfg)),["codex"])

    def test_search_terms_and_accents(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            for name in ("Café-api","Shop-web"): (base/name).mkdir()
            (base/"Shop-web"/"package.json").write_text(json.dumps({"dependencies":{"react":"1"}}))
            config=base/"config.json"; cp.save_json(config,{"roots":[{"path":str(base)}]})
            with patch.multiple(cp,CONFIG=config,FAV=base/"f.json",HIST=base/"h.json"):
                app=cp.Launcher()
                app.query="cafe"; self.assertEqual([p.name for p in app.filtered()],["Café-api"])
                app.query="shop react"; self.assertEqual([p.name for p in app.filtered()],["Shop-web"])
                app.query="shop python"; self.assertEqual(app.filtered(),[])

    def test_container_suggestion(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            (base/"one"/".git").mkdir(parents=True)
            (base/"two").mkdir()
            self.assertEqual(cp.suggest_mode(base),"children")
            self.assertEqual(cp.suggest_mode(base/"one"),"project")
            (base/"two"/"pyproject.toml").touch()
            self.assertEqual(cp.suggest_mode(base/"two"),"project")

    def test_add_container_folder(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            (base/"start").mkdir()
            container=base/"clients"
            for name in ("alpha","beta"): (container/name).mkdir(parents=True)
            config=base/"config.json"; cp.save_json(config,{"roots":[{"path":str(base/"start"),"mode":"project"}]})
            with patch.multiple(cp,CONFIG=config,FAV=base/"f.json",HIST=base/"h.json"):
                app=cp.Launcher()
                answers=iter(["1","CLIENTS"])
                with patch.object(cp,"choose_folder",return_value=str(container)), \
                     patch("builtins.input",lambda *_:next(answers)), \
                     patch.object(cp,"leave_screen"), patch.object(cp,"enter_screen"), \
                     patch("builtins.print"):
                    app.add_folder()
                self.assertEqual([p.name for p in app.filtered() if p.group=="CLIENTS"],["alpha","beta"])
                saved=json.loads(config.read_text(encoding="utf-8"))["roots"][-1]
                self.assertEqual((saved["mode"],saved["name"]),("children","CLIENTS"))
                self.assertIn("2 projects",app.status)

    def test_render_fits_every_size(self):
        with tempfile.TemporaryDirectory() as td:
            base=Path(td)
            for group in ("work","lab"):
                for i in range(15): (base/group/f"project-{i}-with-a-longer-name").mkdir(parents=True)
            config=base/"config.json"
            cp.save_json(config,{"roots":[{"name":"WORK","path":str(base/"work")},{"name":"LAB","path":str(base/"lab")}]})
            with patch.multiple(cp,CONFIG=config,FAV=base/"f.json",HIST=base/"h.json"):
                app=cp.Launcher()
                for view in (0,1,2):
                    for cols,lines in ((40,12),(80,24),(96,30),(140,40),(260,60)):
                        app.view=view; app.index=7
                        out=io.StringIO()
                        with patch.object(cp.shutil,"get_terminal_size",return_value=os.terminal_size((cols,lines))), \
                             patch.object(sys,"stdout",out):
                            app.render(app.filtered())
                        rows=re.sub(r"\x1b\[[0-9;?]*[A-Za-z]","",out.getvalue()).split("\r\n")
                        self.assertEqual(len(rows),lines)
                        for row in rows:
                            self.assertEqual(cp.cells(row),cols-1,(view,cols,row))

    def test_update_check_is_cached(self):
        self.assertEqual(cp.parse_version("v1.10.0"),(1,10,0))
        self.assertIsNone(cp.parse_version("v1.0.0-beta"))
        newer={"tag":"v99.0.0","url":"https://example.invalid","assets":{}}
        with tempfile.TemporaryDirectory() as td, patch.object(cp,"UPDATE",Path(td)/"update.json"):
            with patch.object(cp,"fetch_latest",return_value=newer) as fetch:
                self.assertEqual(cp.check_update(now=1000)["tag"],"v99.0.0")
                cp.check_update(now=2000)
                self.assertEqual(fetch.call_count,1)
                cp.check_update(now=1000+90000)
                self.assertEqual(fetch.call_count,2)
            with patch.object(cp,"fetch_latest",return_value=dict(newer,tag="v"+cp.VERSION)):
                self.assertIsNone(cp.check_update(force=True))

    def test_install_update_verifies_checksum(self):
        import hashlib, zipfile
        buf=io.BytesIO()
        with zipfile.ZipFile(buf,"w") as zf:
            zf.writestr("install.py","")
            zf.writestr("launcher.py","")
        package=buf.getvalue()
        name="AgentProjectLauncher-v9.9.9.zip"
        info={"tag":"v9.9.9","url":"u","assets":{name:"zip","SHA256SUMS.txt":"sums"}}
        calls=[]
        def run(cmd,cwd):
            calls.append(cmd)
            return subprocess.CompletedProcess(cmd,0)
        good=f"{hashlib.sha256(package).hexdigest()}  {name}\n".encode()
        with patch("builtins.print"):
            with patch.object(cp,"http_get",lambda url,timeout=5:package if url=="zip" else good):
                cp.install_update(info,run=run)
            self.assertEqual(calls[0][-1],"--update")
            with patch.object(cp,"http_get",lambda url,timeout=5:package if url=="zip" else b"0"*64+b"  "+name.encode()):
                with self.assertRaises(RuntimeError):
                    cp.install_update(info,run=run)
        self.assertEqual(len(calls),1)

    def test_update_archive_rejects_unsafe_paths(self):
        import zipfile
        with tempfile.TemporaryDirectory() as td:
            archive=Path(td)/"bad.zip"
            with zipfile.ZipFile(archive,"w") as zf:
                zf.writestr("../escape.txt","x")
            with self.assertRaises(RuntimeError):
                cp.safe_extract(archive,Path(td)/"out")
            self.assertFalse((Path(td)/"escape.txt").exists())

    def test_installer_explicit_paths(self):
        with tempfile.TemporaryDirectory() as td:
            home=Path(td)
            projects=home/"projects"
            (projects/"Example").mkdir(parents=True)
            env=dict(os.environ,HOME=str(home),USERPROFILE=str(home))
            installer=Path(__file__).parent/"install.py"
            # Avoid creating shortcuts on a real Windows desktop in CI.
            if os.name=="nt":
                self.skipTest("Installer creates a native desktop shortcut; manual test required.")
            command=[sys.executable,str(installer),"--root",str(projects),"--agent","codex"]
            result=subprocess.run(command,env=env,capture_output=True,text=True,timeout=15)
            self.assertEqual(result.returncode,0,result.stderr)
            cfg=json.loads((home/".agent-project-launcher"/"config.json").read_text())
            self.assertEqual([r["path"] for r in cfg["roots"]],[str(projects)])
            self.assertEqual(cfg["defaultAgent"],"codex")

if __name__=="__main__": unittest.main()
