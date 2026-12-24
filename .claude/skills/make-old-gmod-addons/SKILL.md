---
name: make-old-gmod-addons
description: "Write, fix, port or check add-ons for OLD Garry's Mod versions: GMod 9, 10, 11 or 12 (2005-2012, before GMod 13). Use it for Lua weapons (SWEP), entities (SENT), tools (STool), gamemodes, server scripts or menus when the person names one of these versions, an old build such as v83, or old things such as umsg, datastream, info.txt, ModInfo.txt or Toybox. Has notes, templates, function lists and a checker. Not for today's Garry's Mod 13."
---

# Making add-ons for old Garry's Mod (9, 10, 11 and 12)

This kit is for writing and fixing add-ons that run on **GMod 9, 10, 11 or 12** (2005–2012, builds v0–v142).

**You know GMod 13 Lua by habit. That code breaks here.** Do not trust your memory of the API. Look things up in this kit. All paths below start in the folder of this file.

## 1. Pick the version first

Take the version from the request. If it is missing, ask which game version it is for. If nobody can answer, use GMod 12 and say so.

- **GMod 9 is a different world**: Lua 5.0, server only, other function names, other folders. Read `docs/gmod9.md` first and skip section 3. Never change a GMod 10–12 add-on into a GMod 9 one by swapping names. Write it new.
- "GMod 12" means many builds. Unless the person names a build, write for the first one: v4 (GMod 10, because v0–v3 cannot load Lua from add-ons), v33 (GMod 11), v83 (GMod 12). See `docs/versions.md`.
- For more than one version of 10, 11 and 12, write for the oldest one. GMod 9 always needs its own add-on.

## 2. Copy a template, do not start from nothing

- `templates/gmod9_template`: a weapon and a server script.
- `templates/gmod10_template`, `gmod11_template`, `gmod12_template`: weapon, entity and tool in a correct add-on folder.
- `examples/bounce_pad_kit`: a finished mod with weapon, entity, tool, effect, user message, undo, limits and duplicator support. One code base for 10 (v15+), 11 and 12.

Put new add-ons into `my_addons/<name>/` of the project you work in, unless the person names a place. Delete the parts nobody asked for: a weapon needs no entity, tool or server script. Rename the class folders (GMod 9: the weapon file and its folder), the tool file and every text that contains the old name. Use a prefix, so that names do not clash with other add-ons.

**To port an existing add-on:** leave the original as it is. Run the checker over it first, the errors are your to-do list. Then copy the template and move the code over part by part. Keep the class names, because saves and other add-ons use them. Leave the author empty if you do not know it. Tell the person what works differently now.

## 3. Rules that are broken most often (GMod 10 to 12)

| Never write (GMod 13) | Write (GMod 10–12) |
|---|---|
| `net.*`, `util.AddNetworkString` | `umsg` + `usermessage.Hook`; `concommand` from the client; `datastream` for tables (v56+) |
| `ent:SetColor( Color( ... ) )` | `ent:SetColor( r, g, b, a )` |
| `self:NetworkVar(...)` | `self.Entity:SetNetworkedInt(...)`, in a weapon `self.Weapon:SetNetworkedInt(...)`; or `DTVar` (v72+) |
| `IsValid( ent )` | `ent and ent:IsValid()` |
| `self:SetHoldType( "pistol" )` | `if ( self.SetWeaponHoldType ) then self:SetWeaponHoldType( "pistol" ) end` |
| `surface.CreateFont( name, { ... } )` | `surface.CreateFont( "Arial", 24, 700, true, false, "Name" )` |
| `file.Read( path, "DATA" )` | `file.Read( path )` |
| `EntityTakeDamage( ent, dmginfo )` | `( ent, inflictor, attacker, amount, dmginfo )` |
| `SpawnFunction( ply, tr, ClassName )` | `SpawnFunction( ply, tr )`, class name written out |
| `AdminOnly = true` (weapons ignore it, entities only know it on late builds) | `Spawnable = false`, `AdminSpawnable = true` |
| `tool.x.name` | `Tool_x_name` |
| `addon.json`, `lua/entities/x.lua`, `AddCSLuaFile()` | `info.txt`, `lua/entities/x/init.lua` + `cl_init.lua` + `shared.lua`, `AddCSLuaFile( "shared.lua" )` |

Before v15 `self` is only a table: call functions of the game on `self.Entity`, or `self.Weapon` in a weapon. That works on every build. A spawnable entity needs `ENT:SpawnFunction`. An add-on needs `info.txt`. A weapon with `ClipSize = -1` must not call `CanPrimaryAttack`, because that always answers no. Full list: `docs/changes-12-to-13.md`.

## 4. Look up what you are not sure about

| Question | File |
|---|---|
| Anything about GMod 9 | `docs/gmod9.md`, all functions: `docs/gmod9-functions.md` |
| What the everyday calls do, with their traps | `docs/common-calls.md` |
| Folders, `info.txt`, who gets which file | `docs/addon-layout.md` |
| Weapons, entities, tools, undo, limits | `docs/weapons-entities-tools.md` |
| Effects, gamemodes, menus, fonts | `docs/effects-gamemodes-menus.md` |
| Sending data | `docs/networking.md` |
| Ready code for magazines and reloading, explosions, menus, sounds, lights, saving | `docs/recipes.md` |
| Which build has what | `docs/versions.md` |
| Does this function exist, and since when? | search the name in `tools/data/old_api_names.json`, for GMod 9 in `tools/data/gmod9_api_names.json` |
| Does this constant exist (`ACT_VM_RELOAD`, `SOLID_VPHYSICS`)? | search the name in `tools/data/old_constants.json`, groups in `docs/common-calls.md` |
| Where does a rule come from? | `docs/sources.md` |

Wikis and search results show GMod 13 unless they say otherwise. The old wiki is at https://maurits.tv/data/garrysmod/wiki/wiki.garrysmod.com/, the GMod 9 functions are at https://gmod9.github.io/lua-docs/. Do not open gmods.org or its file host: they refuse automatic tools. The person can browse them by hand.

## 5. Check before you say it is done

The checker needs Python 3 and nothing else. If `python` is not found, try `py` or `python3`. When you work in another folder, write the full path to `tools/check_addon.py`.

```
python tools/check_addon.py <add-on folder> --target v83
python tools/check_addon.py <add-on folder> --target 12
python tools/check_addon.py <add-on folder> --target 9
```

`--target` takes `9`, a build like `v83`, or `10`, `11`, `12` for the **last** build of that version. For 10 to 12 run it for the first and the last build of every version you promise. GMod 10 and 12 together: `v4`, `10`, `v83`, `12`. Fix every ERROR. Read every WARNING and fix it or explain it. `-- check: ok` at the end of a line silences that line; use it only for a false alarm.

## 6. Be honest

- The checker reads code. It does not run the game. It knows functions and constants, but not models, sounds or effects. Say "passes the checker", never "works in the game", unless the person tried it.
- Many old functions have no known first build. A clean check for a very early build means "nothing known is wrong", not "everything exists".
- Name the build range you wrote for, and anything marked `unverified` that you used. For GMod 9 always say that `ModInfo.txt` is a guess, and name functions that no real script uses (no mark in the "Seen" column of `docs/gmod9-functions.md`).
- Do not download old game builds, and do not change the person's Steam or GMod folders, unless they ask for it.
- Modern linters such as glualint call `self.Entity`, `self.Weapon`, `self.Owner` and `SetNetworkedInt` outdated. Ignore that here.
