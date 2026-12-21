# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.1.0] - 2026-12-21

### Added

- Press **N** to add a single project or a container folder, whose child folders all load as projects. The launcher suggests the option from the folder's contents and saves the choice in `config.json`. Before, **N** added one folder for the current session only.
- Sort and group the **All** view by configured folder, with a colored heading per group and favorites first within each group.
- Show a scrollbar, per-view counters, empty-state hints and the launcher version.
- Check GitHub Releases for a new version once a day in the background and show it in the header. Press **U** to download it, verify its SHA-256 checksum, and run the new installer while keeping your settings. Set `checkForUpdates` to `false` to turn off the check.
- Add `install.py --update` to reinstall over an existing installation without prompts, and `--check-update` to the launcher.
- Add the `useTerminalBackground` setting, `NO_COLOR` support and the `--version` flag.

### Changed

- Paint the interface with the palette of the terminal preview, including its dark background, so it looks the same in every terminal.
- Lay out the project list in aligned name, group, stack and branch columns that adapt to the window width. Size the list to its content and give the remaining width to the detail pane.
- Show the detail fields as labeled rows, shorten paths under the home folder to `~`, and dim the actions the current agent doesn't support.
- Match search terms independently and ignore accents. Include the Git branch in search and allow the arrow keys while typing.
- Redraw on window resize and without clearing the screen, which removes flicker.
- Scan project folders concurrently and cache path lookups for faster startup and rendering.
- Suggest **Container** or **Project** in the installer based on the folder's contents.
- Open the configuration in the system's default application when VS Code isn't installed.

### Fixed

- A corrupt favorites or history file no longer prevents the launcher from starting. An invalid `config.json` reports the file and the error.

## [1.0.2] - 2026-12-21

### Changed

- Make Spanish the default README language, keep the full English guide, and surface the download links and compatibility badges.
- Provide a copyable installation prompt that hands folder and agent selection to the interactive installer.
- Document how to keep an external project as a favorite or add a persistent project folder or container after installation.

## [1.0.1] - 2026-12-21

### Added

- Automate stable GitHub Releases from version tags after the full test matrix passes. Each release includes a ZIP of tracked files, a SHA-256 checksum, and these changelog notes.

### Changed

- Update the installer and example configuration to version 1.0.1.
- Show the latest stable release and the status of CI on `main` in the README.
- Document the automated release procedure and align the English and Spanish installation instructions with Python 3.9+ support.

### Fixed

- Run the Linux Python 3.9 CI job on Ubuntu 24.04 for runner compatibility.

## 1.0.0 — Initial public edition

- Original neutral folder/terminal icon. Cross-platform terminal UI and interactive installation.
- Explicit folder selection (no personal defaults).
- Claude Code, Codex CLI, Antigravity CLI and user-defined command profiles.
- Search, favorites, history, stack and Git branch detection.
- Optional Apache/Nginx virtual host integration and VS Code shortcut.
- Optional migration from the earlier local Claude Projects prototype.
- Unit tests and a Windows/macOS/Linux CI matrix.

[1.1.0]: https://github.com/SeBytev3/agent-project-launcher/compare/v1.0.2...v1.1.0
[1.0.2]: https://github.com/SeBytev3/agent-project-launcher/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/SeBytev3/agent-project-launcher/compare/v1.0.0...v1.0.1
