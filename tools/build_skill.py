"""Build the skill folders for Claude Code and OpenAI Codex from this kit.

    python tools/build_skill.py            write both copies again
    python tools/build_skill.py --check    only say if they are up to date (exit code 1 if not)

Both copies are the same. Edit the kit itself (AGENTS.md, docs, templates, examples, tools), never the copies.
"""

import argparse
import re
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
NAME = "make-old-gmod-addons"
DESCRIPTION = (
    "Write, fix, port or check add-ons for OLD Garry's Mod versions: GMod 9, 10, 11 or 12 (2005-2012, before GMod 13). "
    "Use it for Lua weapons (SWEP), entities (SENT), tools (STool), gamemodes, server scripts or menus when the person "
    "names one of these versions, an old build such as v83, or old things such as umsg, datastream, info.txt, "
    "ModInfo.txt or Toybox. Has notes, templates, function lists and a checker. Not for today's Garry's Mod 13."
)
COPIES = [KIT / ".claude" / "skills" / NAME, KIT / ".agents" / "skills" / NAME]  # Claude Code, Codex
FOLDERS = ["docs", "templates", "examples", "tools"]
LEAVE_OUT = {"build_skill.py"}


def skill_text():
    """SKILL.md is AGENTS.md without the lines that are only true in this folder."""
    text = (KIT / "AGENTS.md").read_text(encoding="utf-8")
    text = re.sub(r"<!-- only in this folder -->\n.*?<!-- end -->\n\n?", "", text, flags=re.S)
    return f'---\nname: {NAME}\ndescription: "{DESCRIPTION}"\n---\n\n{text}'


def wanted_files():
    """What a copy must hold: {path inside the skill: content}."""
    files = {"SKILL.md": skill_text().encode("utf-8")}
    for folder in FOLDERS:
        for path in sorted((KIT / folder).rglob("*")):
            if path.is_file() and path.name not in LEAVE_OUT and "__pycache__" not in path.parts:
                files[path.relative_to(KIT).as_posix()] = path.read_bytes().replace(b"\r\n", b"\n")
    return files


def present_files(copy):
    return {p.relative_to(copy).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
            for p in copy.rglob("*") if p.is_file() and "__pycache__" not in p.parts}


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the skill folders for Claude Code and Codex.")
    parser.add_argument("--check", action="store_true", help="change nothing, only compare")
    options = parser.parse_args(argv)
    files = wanted_files()
    outdated = False
    for copy in COPIES:
        same = copy.is_dir() and present_files(copy) == files
        shown = copy.relative_to(KIT).as_posix()
        if options.check:
            print(f"{shown}: {'up to date' if same else 'OUT OF DATE, run tools/build_skill.py'}")
            outdated = outdated or not same
            continue
        if copy.is_dir():
            shutil.rmtree(copy)
        for name, content in files.items():
            target = copy / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        print(f"{shown}: {len(files)} files written")
    return 1 if outdated else 0


if __name__ == "__main__":
    sys.exit(main())
