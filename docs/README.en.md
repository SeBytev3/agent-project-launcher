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
- A column layout: name, stack and Git branch line up, and the **All** view groups projects under a colored heading per folder.
- A detail pane that takes whatever width the list doesn't need, with the actions the current agent supports.
- Add a single project or a container folder to load every project in its child folders. The launcher suggests the right option from what it finds.
- Keyboard navigation, multi-word and accent-insensitive search, favorites and recent projects.
- Multiple coding agents, with a customizable command-profile mechanism.
- Framework detection and Git branch labels.
- Open in VS Code, the file manager, or a local shell.
- Optional Laragon / Apache / Nginx virtual host inspection.
- Update notices: the launcher tells you when a new release is out and installs it with **U** after verifying its SHA-256 checksum.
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

Press **N** in the launcher, pick a folder in the graphical picker or type its path, and choose how to add it:

| Option | What it does | Example |
|---|---|---|
| **Container** | Adds each immediate child folder as a project. | `~/code/clients` holding `alpha/`, `beta/` and `gamma/` |
| **Project** | Adds the folder itself as one project. | `~/code/my-api` |

The launcher suggests **Container** when the folder isn't a project but its children are, for example because they hold a Git repository, `package.json`, `pyproject.toml` or another known marker. Press **Enter** to accept, or type `1` for **Container** or `2` for **Project**, then name the group.

The folder is saved in `config.json` and kept across sessions. Projects you create later inside a container appear when you press **R**. To remove a folder, press **G** and delete its `roots` entry, or run the [interactive installer](#quick-start) again, which offers the same two options.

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
| O | Open configured URL | N | Add a project or a folder of projects |
| R | Refresh | G | Edit configuration |
| L | Open configured Laragon | U | Check for and install an update |
| PgUp / PgDn | Jump a page | Home / End | First / last project |
| Esc | Clear search / exit | | |

Search matches project name, path, group, detected stack and branch. Type several words (`api python`) to narrow results; accents are ignored. Arrow keys work while typing, and **Enter** closes the search box but keeps the filter. The detail pane appears at 96+ columns and the screen redraws when the window is resized; a window around 120×30 is recommended.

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

The interface paints its own dark background so it looks the same in any terminal. To keep your terminal theme's background or transparency, set `"useTerminalBackground": true` in `config.json`. Set the [`NO_COLOR`](https://no-color.org/) environment variable to turn colors off.

For Apache/Nginx integration, configure `vhostDirs` with engine and config directory (e.g. a sites-enabled directory). Laragon can be configured with an explicit installation path. The parser recognizes common root and server-name directives, not all includes, variables, or custom ports. Detected URLs are not evidence of DNS resolution or a running server; non-.test URLs require confirmation.

## Updating and uninstalling

**Knowing when a new version is out**

- **In the launcher.** On startup the launcher asks GitHub Releases for the latest stable version in the background. When a newer one exists, the header shows `Update vX.Y.Z · U`. It checks at most once a day, never delays the interface, and stays silent when offline.
- **On GitHub.** Choose **Watch → Custom → Releases** on the repository to be notified of every release, or subscribe to the [`releases.atom`](https://github.com/SeBytev3/agent-project-launcher/releases.atom) feed in an RSS reader.
- **From a terminal.** `agent-project-launcher --check-update` reports whether you are up to date. On Windows, append `--check-update` to the manual command printed by the installer.

**Updating**

Press **U** in the launcher. It shows the new version with a link to its notes and asks for confirmation. It then downloads the release ZIP, checks its SHA-256 against the published `SHA256SUMS.txt`, and runs the new installer with `--update`. That mode keeps your folders, favorites, history and settings, makes a timestamped backup and refreshes the shortcut. Open the launcher again afterwards.

To update by hand, download the [latest release](https://github.com/SeBytev3/agent-project-launcher/releases/latest) and run `python3 install.py --update` (`py -3 install.py --update` on Windows). Without `--update`, the installer opens its interactive guide with your folders loaded and can import an earlier Claude Projects configuration after confirmation.

> Version 1.0.2 and earlier don't include the updater, so update by hand once.

The check sends one anonymous request to GitHub's public API and caches the answer in `~/.agent-project-launcher/update.json`. Set `"checkForUpdates": false` in `config.json` to turn it off; **U** still checks on demand.

To uninstall, close the launcher, remove its desktop shortcut or `~/.local/bin/agent-project-launcher`, then remove the user directory after backing up any saved preferences. Your projects and agents are not affected.

## Troubleshooting

| Problem | What to check |
|---|---|
| Agent not found | Run the agent's version command in your normal terminal; verify PATH, then press R. |
| No projects | Check configured paths and whether they use container or project mode. |
| Graphical picker doesn't open | Use A and enter the exact path. Tk/display support is optional. |
| Narrow or distorted UI | Widen the terminal; use a Unicode-capable font. |
| Colors look wrong | Use a 24-bit color terminal such as Windows Terminal, iTerm2 or most Linux terminals. Try `"useTerminalBackground": true` or set `NO_COLOR`. |
| A container misses a project | Only immediate child folders are scanned; hidden folders and `excludedFolders` are skipped. Press R after creating a folder. |
| URL missing | Verify the configured virtual host directory and actual server configuration. |
| Shortcut doesn't recognize agents | Run from your interactive shell, where your PATH is configured. |

## Development

```bash
python -m unittest -v
python -m compileall -q launcher.py install.py
```

The repository includes a cross-platform CI matrix for Windows, Linux and macOS. Local tests exercise discovery, search, container folders, agent command mapping, installer behavior and interface rendering at several terminal sizes, without network calls. GUI shortcuts and actual authenticated agent sessions require platform-specific manual validation.

## Releases

Maintainers push an annotated `vX.Y.Z` tag for a commit that has passed CI on `main`. GitHub Actions reruns the full test matrix, verifies the tagged version and publishes the stable release with its ZIP, checksum and changelog notes. See the [release checklist](RELEASE-CHECKLIST.md) for the exact steps.

Released under the [MIT license](../LICENSE). See [CONTRIBUTING.md](../CONTRIBUTING.md), [SECURITY.md](../SECURITY.md) and [CHANGELOG.md](../CHANGELOG.md).

---

<div align="center">Built for developers who like their terminal and want fewer steps between idea and code.</div>
