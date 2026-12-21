import json
import os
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
                app.view=0; app.query="be"; self.assertEqual([p.name for p in app.filtered()],["Beta"])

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
