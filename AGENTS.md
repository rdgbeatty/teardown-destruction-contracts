# Demolition Career

- Python: run tools with `~/.demolition-career-venv/bin/python` (it has `lupa` for the offline checks and `uv` for Serena). The venv lives outside the repo because OneDrive syncs this folder, and it keeps the system Python untouched. Recreate it with `python3 -m venv ~/.demolition-career-venv && ~/.demolition-career-venv/bin/pip install lupa uv`.
- Git: when a piece of work is complete and the offline checks are green, commit it and push `main` to `origin` without waiting to be asked. Split unrelated changes into separate commits. Say in the commit or the reply what was not verified in game.
