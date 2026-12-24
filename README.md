# Old GMod Add-on Kit

This folder helps AI coding agents (Claude Code, OpenAI Codex and others) make add-ons for **old versions of Garry's Mod: 9, 10, 11 and 12**. Without it, they write code for today's GMod 13, and that code does not run on the old versions.

## How to use it

Open this folder in Claude Code or Codex and ask for what you want. Always say the version. For example:

> Make a weapon for GMod 12 that shoots watermelons.

> Make a tool for GMod 10 that turns props upside down.

> Make a weapon for GMod 9 that freezes props.

The agent reads its instructions by itself, copies a template, writes the add-on into `my_addons`, and checks it.

## Which versions, and how sure

| Version | What you can make | How good the sources are |
|---|---|---|
| **GMod 9** (2005) | Weapons, server scripts, gamemodes. There were no scripted entities or tools, and no Lua on the player's side | Good: the game's own Lua files and mod folders, two lists of functions that agree, and more than 100 other real scripts of the time |
| **GMod 10** (2006–2007) | Weapons, entities, tools, effects, gamemodes | Good from build v15 on. Before that partly a guess |
| **GMod 11** (2008–2010) | The same, and better menus | Good |
| **GMod 12** (2010–2012) | The same | Best: the files of two real GMod 12 builds (v111 and v139), changelogs, the old wiki, and 1,210 real Toybox scripts |

Details, and an answer to "is the old wiki complete?", are in [docs/sources.md](docs/sources.md).

## Put an add-on into the game

**GMod 10, 11 and 12:** copy the add-on folder (the one with `info.txt` in it) into the `addons` folder of your old GMod, then restart the game:

`...\garrysmod\garrysmod\addons\`

Try it with `examples\bounce_pad_kit` first. It is made for GMod 10 (build v15 or later), 11 and 12, and adds:

- **Bounce Pad**: jump on it and it throws you into the air. Props bounce too.
- **Bounce Pad tool**: places pads with the power and colour you choose.
- **Bounce Gun**: left click pushes things away, right click near a wall or floor throws you back.

**GMod 9:** copy the `lua` folder of the add-on into your `gmod9` folder and start a map. Try it with `templates\gmod9_template`. More about this is in [docs/gmod9.md](docs/gmod9.md).

## Use it as a skill in all your projects

A **skill** is a folder with instructions that an agent loads when a task fits. This kit is also a skill, named `make-old-gmod-addons`. Inside this folder both programs find it by themselves:

- Claude Code: `.claude\skills\make-old-gmod-addons`
- Codex: `.agents\skills\make-old-gmod-addons`

To have it in **every** project, copy it into your user folder. Do this from inside this folder. For Claude Code:

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null; Copy-Item -Recurse -Force ".claude\skills\make-old-gmod-addons" "$HOME\.claude\skills\"
```

For Codex:

```powershell
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null; Copy-Item -Recurse -Force ".agents\skills\make-old-gmod-addons" "$HOME\.agents\skills\"
```

Then ask as usual. To call it by name, type `/make-old-gmod-addons` in Claude Code or `$make-old-gmod-addons` in Codex. Where these folders are and how they work is described by [Claude Code](https://code.claude.com/docs/en/skills) and [Codex](https://developers.openai.com/codex/skills).

**Which one do I edit? Neither.** Both are copies. Change the files in the main folder (`AGENTS.md`, `docs`, `templates`, `examples`, `tools`), then run this to renew both copies:

```powershell
py tools\build_skill.py
```

If you copied the skill into your user folder, copy it there again as well.

**Does Codex need a paid plan?** Not to try it: the Free and Go plans include a small amount of Codex in the ChatGPT desktop app, as far as it has reached your account. For the command line, the editor extension and the web version, OpenAI lists the Plus plan ($20 a month) or higher, or an API key that you pay by use. The skill itself costs nothing. Source: [Codex pricing](https://developers.openai.com/codex/pricing), read on 23 December 2026.

## Check an add-on yourself

```powershell
py tools\check_addon.py examples\bounce_pad_kit --target 12
```

Change `12` to `9`, `10` or `11` for another version. **ERROR** means it will not work on that version. **WARNING** means look at it again. The checker only reads files and changes nothing.

## What is in here

| Folder or file | What it is |
|---|---|
| `templates\` | A small start for each version. GMod 9: a weapon and a server script. The others: a weapon, an entity and a tool |
| `examples\` | The finished Bounce Pad Kit |
| `docs\` | Notes about the old versions, with the source of each fact |
| `tools\` | The checker, its lists of functions, and the skill builder |
| `tests\` | Tests for the checker, with good add-ons and wrong ones |
| `AGENTS.md`, `CLAUDE.md` | Instructions that AI agents load by themselves |
| `.claude\`, `.agents\` | The two copies of the skill. Do not edit them |

Do not install anything from `tests\samples\bad` or `tests\samples\gmod9_bad`. Those add-ons are wrong on purpose.

## Old add-ons to look at

The best places with real code, what each is good for and its licence are in [docs/sources.md](docs/sources.md). These two are for you to browse by hand:

- [gmods.org](https://gmods.org): a copy of the old garrysmod.org. It blocks automatic tools, so an AI agent cannot open it for you.
- [gm9.frag-net.com](https://gm9.frag-net.com): files for GMod 9.

Old scripts can be harmful. Read them, or let an agent read them, before you put them into your game.

## What was tested, and what was not

**Tested:**

- The checker has 53 tests of its own, and all pass.
- All templates and the Bounce Pad Kit pass the checker without a message, on the first and last build they are made for.
- The checker also read 1,210 real Toybox scripts for GMod 12. About 87 of 100 gave no message at all, so false alarms are rare.
- The function lists and rules were compared with the files of two real GMod 12 builds, v111 and v139. Two wrong rules were found and corrected. The checker now finds no error in the game's own scripts of v139.
- The checker read 212 real GMod 9 files, half of them from the game itself. It knew every function in them that really exists.
- The list of 2,258 constants (such as `ACT_VM_RELOAD`) comes from the files of v139 and, for GMod 10, from wiki pages of December 2006.
- Both skill copies work from their own folder, and the two copy commands above were tried on an empty test folder.
- Two AI agents that knew nothing but the skill made a GMod 9 weapon and moved a GMod 13 weapon to GMod 10 and 12. Both results pass the checker. What they found unclear was corrected.

**Not tested:**

- **Nothing was run in an old Garry's Mod**, because none was started for this. The files of the two GMod 12 builds were only read. "Passes the checker" means that no known mistake is in it, not that it works in the game.
- The skill was not loaded in Codex. The Claude Code session that made the skill did not see it yet, so loading it in a new session is still to be tried. Both folders follow the official instructions.

If something does not work in the game, copy the red error text from the console and give it to the agent, together with your version. The facts nobody could confirm are listed at the end of [docs/sources.md](docs/sources.md).
