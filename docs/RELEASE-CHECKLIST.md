# Maintainer's release checklist

## Prepare and test

- [ ] Set the same `X.Y.Z` version in `launcher.py` (`VERSION`, which `install.py` imports) and `config.example.json`.
- [ ] Add a non-empty `## [X.Y.Z] - YYYY-MM-DD` entry to `CHANGELOG.md` with the release notes.
- [ ] Review the tracked files and example configuration for credentials, personal or company information, and local paths. `git archive` includes tracked files even if `.gitignore` now matches them.
- [ ] Review the English and Spanish READMEs and the installation prompt for consistency.
- [ ] Run `python -m unittest -v` and `python -m compileall -q launcher.py install.py`.
- [ ] Record any platform-specific manual checks separately, including desktop shortcuts and authenticated agent sessions.
- [ ] Push the release commit to `main` and confirm the Windows, macOS and Linux test matrix passes for that exact commit.

## Tag and verify

- [ ] Check that the version has no existing tag or release. Create an annotated tag for the tested commit and push that tag. Replace `X.Y.Z` and `<tested-commit-sha>` with the release values.

  ```bash
  git tag -a vX.Y.Z <tested-commit-sha> -m "Release vX.Y.Z"
  git push origin refs/tags/vX.Y.Z
  ```

- [ ] Watch the tag's workflow run. The publish job starts after the full matrix passes. It validates the tag and internal version, extracts the matching changelog entry, and publishes with the runner's `GITHUB_TOKEN`.
- [ ] Verify that GitHub lists the new release as the latest stable version with `AgentProjectLauncher-vX.Y.Z.zip`, `SHA256SUMS.txt`, and the expected notes. Download the assets and compare the ZIP's SHA-256 to the recorded checksum. With `sha256sum` available, run `sha256sum -c SHA256SUMS.txt` in the download directory. On Windows, compare `Get-FileHash -Algorithm SHA256 AgentProjectLauncher-vX.Y.Z.zip` with the checksum file.

If the tag run fails because of a transient runner or API error, rerun the failed jobs after resolving the error. If GitHub already has a release or draft for the tag, inspect it before retrying. The workflow stops when either exists. Treat published tags as immutable and use a new version for fixes that require changing the tagged commit.
