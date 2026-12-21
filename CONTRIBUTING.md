# Contributing

Thanks for helping make local coding-agent workflows easier.

1. Fork the repository and create a focused branch.
2. Run `python -m unittest -v` and `python -m compileall -q launcher.py install.py`.
3. Test terminal behavior on your operating system; include the OS, terminal and Python version in your pull request.
4. For agent adapters, link official CLI documentation and test each action. Do not assume all agents support resume or planning.
5. Keep runtime dependencies optional. Preserve user-controlled paths and agent permission modes.

Use synthetic test projects. Never commit personal configuration, credentials, traces or real project paths. New agents should use argument arrays, not shell strings. Avoid automatic dependency installs or permission escalation.
