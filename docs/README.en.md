<div align="center">

<img src="../assets/logo.png" alt="Agent Project Launcher logo" width="112">

# Agent Project Launcher

**Your projects. Your coding agent. One terminal.**

A lightweight, cross-platform terminal dashboard for launching coding agents in the right project directory.

[![Latest release](https://img.shields.io/github/v/release/SeBytev3/agent-project-launcher?color=3dc6b8)](https://github.com/SeBytev3/agent-project-launcher/releases/latest)
[![CI on main](https://github.com/SeBytev3/agent-project-launcher/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/SeBytev3/agent-project-launcher/actions/workflows/ci.yml?query=branch%3Amain+event%3Apush)

![Python 3.9 or newer](https://img.shields.io/badge/Python-3.9%2B-3776AB?logo=python&logoColor=white)
![Windows, macOS and Linux](https://img.shields.io/badge/Platforms-Windows%20%7C%20macOS%20%7C%20Linux-24292f)
![Zero third-party Python dependencies](https://img.shields.io/badge/Runtime_dependencies-0-2ea44f)
[![MIT license](https://img.shields.io/badge/License-MIT-3dc6b8)](../LICENSE)

[Quick start](#quick-start) · [Agent support](#agent-support) · [Installation prompt](#install-with-an-ai-assistant) · [Español](../README.md)

</div>

## Why?

Working across multiple repositories shouldn't mean navigating through folders every time you want to start a coding session. Agent Project Launcher discovers projects in the directories **you choose**, displays their technology and Git branch, and starts your preferred agent from the selected workspace.

![Agent Project Launcher terminal interface](assets/terminal-preview.png)

*Rendered from the launcher’s actual terminal output using fictional projects. The interface adapts to your terminal and local configuration.*

## Features

- Explicit multi-directory setup: no built-in personal project folders.
- Keyboard navigation, instant search, favorites, recent projects and a detail pane.
- Multiple coding agents, with a customizable command-profile mechanism.
- Framework detection and Git branch labels.
- Open in VS Code, the file manager, or a local shell.
- Optional Laragon / Apache / Nginx virtual host inspection.
- Local-only launcher data; no account system or launcher telemetry.
- User-level installation, backups and optional migration from the earlier Claude Projects prototype.

## Quick start

### Requirements

- Python 3.9+ available in your terminal.
- An ANSI-capable terminal (Windows Terminal recommended on Windows).
- At least one coding agent installed and authenticated separately.
- Optional: Git for cloning and branch detection; VS Code for editor shortcuts; Tk for a graphical folder picker.

Clone the repository and enter its directory:

```bash
git clone https://github.com/SeBytev3/agent-project-launcher.git
cd agent-project-launcher
```

Or download and extract the ZIP from the [latest stable release](https://github.com/SeBytev3/agent-project-launcher/releases/latest). Releases produced by GitHub Actions include `SHA256SUMS.txt` for verifying the ZIP.

**Windows**

```powershell
py -3 install.py
```

**macOS / Linux**

```bash
python3 install.py
```

The installer starts with an empty list for a fresh installation.

1. Press **A** to type a path or **G** to use the graphical picker if available.
2. Choose **Container** to discover immediate child directories; choose **Project** to add one exact directory.
3. Add as many directories as needed. Press **X** to remove one and **Enter** to confirm.
4. Select your preferred agent from those detected on PATH, or keep Claude Code as the default.
5. Launch from the desktop shortcut on Windows/macOS or from `~/.local/bin/agent-project-launcher` on Linux/macOS.

If no graphical picker is available, the installer falls back to entering paths manually. No administrator permissions are required.

### Scriptable installation

The same installer accepts explicit repeatable paths, making automation predictable.
Replace the example paths with directories you own.

```bash
python3 install.py --root "$HOME/workspace" --project "$HOME/one-project" --agent claude
```

```powershell
py -3 install.py --root "$HOME\workspace" --project "$HOME\one-project" --agent codex
```

To opt into Laragon integration, append `--laragon "<your Laragon installation path>"`. No project directories are moved or server settings modified.

## Install with an AI assistant

You can paste the ready-to-copy, review-first installation prompt into Claude Code, Codex CLI, or another coding assistant: **[INSTALL_PROMPT.md](../INSTALL_PROMPT.md)**.

The assistant inspects the source, shows you the command and waits for approval. Choose your folders and agent in the interactive installer.

<details>
<summary>Copy installation prompt</summary>

```text
Install Agent Project Launcher from the public repository https://github.com/SeBytev3/agent-project-launcher or the
repository already checked out in this directory.

1. Detect my operating system and verify Python 3.9+ and Git are available.
2. Inspect README.md, install.py and launcher.py before running anything.
3. Show me the exact commands and install destination. Wait for my approval
   before writing files. Do not change system-wide execution policy, shell
   configuration, my projects, agent permissions, or credentials.
4. Open the installer in interactive mode without arguments so I can choose
   folders and the agent in its setup guide. Do not ask for those paths in chat.
   If you cannot open an interactive terminal, give me the command to run.
5. Run the unit tests and, after installation, use --list locally to check
   discovery. Do not upload the list or paste private paths into a public
   issue. Show me the launch command and any missing dependencies.
```

</details>

## Adding folders after installation

- **External project.** Press **N** in the launcher and select a folder. Press **F** on the newly added project to keep it in Favorites across sessions.
- **Saved project or container.** Run the [interactive installer](#quick-start) again. It loads your saved folders. Press **A** or **G**, add the new path, choose **Project** or **Container**, and confirm with **Enter**. If the launcher is still open, press **R** to refresh.

## Agent support

| Agent | Executable | New session | Continue | Resume picker | Planning |
|---|---|---:|---:|---:|---:|
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | `claude` | ✓ | ✓ | ✓ | ✓ |
| [Codex CLI](https://developers.openai.com/codex/cli/reference) | `codex` | ✓ | ✓ | ✓ | — |
| [Antigravity CLI](https://antigravity.google/docs/cheatsheet/) | `agy` | ✓ | ✓ | — | ✓ |
| Custom command | User-defined | ✓ | Optional | Optional | Optional |

These adapters use documented CLI commands; real agent execution requires an installed agent. Press **A** to cycle through executable profiles detected on PATH. The selection is persisted. Unsupported actions show a message and do not run a command.

Desktop applications (including Codex desktop and Antigravity IDE) are **not** claimed to integrate automatically in this release. Their launch/deep-link support differs by platform; a compatible command can be configured as a custom profile if it explicitly accepts the selected workspace. The launcher is not affiliated with the agent providers.

### Custom command profiles

Press **G** to open the local configuration in VS Code, or edit it with your preferred editor. Add entries under `customAgents` and press **R** to reload.

```json
{
  "customAgents": [
    {
      "id": "my-agent",
      "name": "My Agent",
      "command": "my-agent",
      "new": [],
      "continue": ["resume", "--last"]
    }
  ]
}
```

Arguments are arrays. The executable starts with the selected project as its working directory. Only configure commands you trust; this is not a sandbox. Built-in IDs cannot be overridden by custom profiles.

## Keyboard shortcuts

| Key | Action | Key | Action |
|---|---|---|---|
| ↑ / ↓ | Navigate | Enter | Launch selected agent |
| / | Search instantly | A | Switch available agent |
| Tab | All / favorites / recent | C | Continue |
| F | Toggle favorite | S | Resume picker |
| P | Plan | V | Open VS Code |
| E | File manager | T | Open shell |
| O | Open configured URL | N | Add external folder |
| R | Refresh | G | Edit configuration |
| L | Open configured Laragon | Esc | Clear search / exit |

Search matches project name, path, group, and detected stack. The detail pane appears at 96+ columns; a window around 120×30 is recommended.

## Configuration and privacy

User data lives in `~/.agent-project-launcher/`:

```text
launcher.py
config.json
favorites.json
history.json
backup-<timestamp>/
```

Only the immediate child directories of configured containers are considered. Same-named projects in different locations remain distinct. Paths referring to the same physical directory are deduplicated. The example configuration, [config.example.json](../config.example.json), contains no project paths.

For Apache/Nginx integration, configure `vhostDirs` with engine and config directory (e.g. a sites-enabled directory). Laragon can be configured with an explicit installation path. The parser recognizes common root and server-name directives, not all includes, variables, or custom ports. Detected URLs are not evidence of DNS resolution or a running server; non-.test URLs require confirmation.

## Updating and uninstalling

Run the installer again from a newer checkout. Existing configuration is retained unless you explicitly choose different folders. An existing local Claude Projects installation can be imported, but only after confirmation. The installer creates a timestamped backup of existing launcher files and shortcuts.

To uninstall, close the launcher, remove its desktop shortcut or `~/.local/bin/agent-project-launcher`, then remove the user directory after backing up any saved preferences. Your projects and agents are not affected.

## Troubleshooting

| Problem | What to check |
|---|---|
| Agent not found | Run the agent's version command in your normal terminal; verify PATH, then press R. |
| No projects | Check configured paths and whether they use container or project mode. |
| Graphical picker doesn't open | Use A and enter the exact path. Tk/display support is optional. |
| Narrow or distorted UI | Widen the terminal; use a Unicode-capable font. |
| URL missing | Verify the configured virtual host directory and actual server configuration. |
| Shortcut doesn't recognize agents | Run from your interactive shell, where your PATH is configured. |

## Development

```bash
python -m unittest -v
python -m compileall -q launcher.py install.py
```

The repository includes a cross-platform CI matrix for Windows, Linux and macOS. Local tests exercise discovery, filtering, agent command mapping and installer behavior without network calls. GUI shortcuts and actual authenticated agent sessions require platform-specific manual validation.

## Releases

Maintainers push an annotated `vX.Y.Z` tag for a commit that has passed CI on `main`. GitHub Actions reruns the full test matrix, verifies the tagged version and publishes the stable release with its ZIP, checksum and changelog notes. See the [release checklist](RELEASE-CHECKLIST.md) for the exact steps.

Released under the [MIT license](../LICENSE). See [CONTRIBUTING.md](../CONTRIBUTING.md), [SECURITY.md](../SECURITY.md) and [CHANGELOG.md](../CHANGELOG.md).

---

<div align="center">Built for developers who like their terminal and want fewer steps between idea and code.</div>
