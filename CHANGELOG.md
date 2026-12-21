# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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

[1.0.2]: https://github.com/SeBytev3/agent-project-launcher/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/SeBytev3/agent-project-launcher/compare/v1.0.0...v1.0.1
