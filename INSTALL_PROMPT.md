# Install with your coding agent

Open Claude Code, Codex CLI, or another coding assistant in your own terminal. Paste this prompt after cloning the repository, or provide its verified GitHub URL explicitly.

```text
Install Agent Project Launcher from the public repository https://github.com/SeBytev3/agent-project-launcher or the
repository already checked out in this directory.

1. Detect my operating system and verify Python 3.9+ and Git are available.
2. Inspect README.md, install.py and launcher.py before running anything.
3. Ask me for the exact folders to scan and whether each is a container
   of projects or an individual project. Ask which installed agent to use.
   Do not assume, search, or add my private folders automatically.
4. Show me the exact commands and install destination. Wait for my approval
   before writing files. Do not change system-wide execution policy, shell
   configuration, my projects, agent permissions, or credentials.
5. Run the local installer with explicit repeated --root and/or --project
   flags and an appropriate --agent value. If I want Laragon, ask for its
   installation directory and pass --laragon only when approved.
6. Run the unit tests and execute the installed launcher with --list locally
   to check discovery. Do not upload the list or paste private paths into
   a public issue. Show me the launch command and any missing dependencies.
```

The launcher does not install or authenticate coding agents. Follow their official installation instructions separately if necessary.
