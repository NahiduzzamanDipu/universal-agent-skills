# Installation

See the [README](README.md) for quick setup and the complete [`install.py`](install.py) options. Python 3.10+ is required. No third-party Python packages are needed.

```sh
python install.py --list
python install.py --agent codex --category ui-ux
python install.py --agent claude-code --skill frontend-design --global
python install.py --agent auto --all
python install.py --agent codex --uninstall
```

On Windows, use `py -3` instead of `python` if needed. On macOS/Linux, use `python3` if needed. The installer previews destinations and asks before writing; `--yes` confirms that preview. It does not run third-party scripts or install dependencies.
