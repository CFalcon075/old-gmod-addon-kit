"""Tests for tools/check_addon.py. Run them from the main folder:

    python tests/test_checker.py
"""

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import build_skill  # noqa: E402
import check_addon  # noqa: E402

SAMPLES = ROOT / "tests" / "samples"
TEMPLATES = ROOT / "templates"
EXAMPLES = ROOT / "examples"


def problems(path, target):
    return check_addon.check(path, check_addon.parse_target(target)).problems


def check_code(code, target="12", name="test.lua"):
    """Messages for a piece of Lua code."""
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_text(code, encoding="utf-8")
        return [p.message for p in problems(path, target)]


def run(*arguments):
    """Run the command line. Returns (exit code, printed text)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = check_addon.main([str(a) for a in arguments])
        except SystemExit as stop:
            code = stop.code
    return code, out.getvalue()


class GoodAddons(unittest.TestCase):
    """Nothing at all may be reported, not even a warning."""

    def test_templates(self):
        for version, builds in {"gmod9": ["9"], "gmod10": ["v4", "10"], "gmod11": ["v33", "11"], "gmod12": ["v83", "12"]}.items():
            for target in builds:
                with self.subTest(template=version, target=target):
                    self.assertEqual([], problems(TEMPLATES / f"{version}_template", target))

    def test_each_template_has_all_three_parts(self):
        self.assertEqual(4, len(list(TEMPLATES.iterdir())))
        self.assertTrue((TEMPLATES / "gmod9_template/ModInfo.txt").is_file())
        self.assertTrue((TEMPLATES / "gmod9_template/lua/init/gmod9_template.lua").is_file())
        self.assertTrue((TEMPLATES / "gmod9_template/lua/weapons/gmod9_template/weapon_template.lua").is_file())
        for version in ("gmod10", "gmod11", "gmod12"):
            folder = TEMPLATES / f"{version}_template"
            with self.subTest(template=folder.name):
                self.assertTrue((folder / "info.txt").is_file())
                self.assertTrue((folder / "lua/weapons/template_weapon/shared.lua").is_file())
                self.assertTrue((folder / "lua/entities/template_entity/init.lua").is_file())
                self.assertTrue((folder / "lua/weapons/gmod_tool/stools/template_tool.lua").is_file())

    def test_example_mod_on_every_version(self):
        for target in ("v15", "10", "11", "12"):
            with self.subTest(target=target):
                self.assertEqual([], problems(EXAMPLES / "bounce_pad_kit", target))

    def test_good_samples(self):
        for folder in (SAMPLES / "good").iterdir():
            with self.subTest(sample=folder.name):
                self.assertEqual([], problems(folder, "12"))
        self.assertEqual([], problems(SAMPLES / "gmod9_good", "9"))


class BadAddons(unittest.TestCase):
    def test_every_marked_line_is_reported_and_no_other(self):
        self.assertGreater(self.check_marked_lines(SAMPLES / "bad" / "gmod13_style_addon", "12"), 40)
        self.assertGreater(self.check_marked_lines(SAMPLES / "gmod9_bad", "9"), 35)

    def check_marked_lines(self, root, target):
        """A line with  -- expect: text  must be reported with that text, every other line must be clean."""
        found = problems(root, target)
        marked = 0
        for path in root.rglob("*.lua"):
            name = path.relative_to(root).as_posix()
            for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                here = [p.message for p in found if (p.file, p.line) == (name, number)]
                wanted = re.search(r"-- expect: (.+)$", line)
                with self.subTest(file=name, line=number):
                    if wanted:
                        marked += 1
                        self.assertTrue(any(wanted.group(1) in m for m in here), f"expected '{wanted.group(1)}', got {here}")
                    else:
                        self.assertEqual([], here)
        return marked

    def assert_reported(self, found, file, text):
        self.assertTrue(any(p.file == file and text in p.message for p in found), f"{file}: '{text}' not in\n" + "\n".join(map(str, found)))

    def test_gmod13_layout(self):
        found = problems(SAMPLES / "bad" / "gmod13_style_addon", "12")
        self.assert_reported(found, "info.txt", "addon.json")
        self.assert_reported(found, "lua/entities/new_entity.lua", "Must be a folder")

    def test_broken_files(self):
        found = problems(SAMPLES / "bad" / "broken_files", "10")
        for file, text in {
            "info.txt": "Not valid",
            "weapons/": "lua/weapons/",
            "sounds/": "'sound'",
            "lua/autorun/Missing End.lua": "does not match",
            "lua/autorun/includes.lua": "no such file",
            "lua/effects/single_effect.lua": "Must be a folder",
            "lua/entities/not_sent/cl_init.lua": "Not sent to players",
            "lua/entities/not_sent/shared.lua": "Not sent to players",
            "lua/entities/not_sent/": "ENT.Type is not set",
            "lua/weapons/gmod_tool/shared.lua": "Tool Gun itself",
        }.items():
            with self.subTest(file=file):
                self.assert_reported(found, file, text)
        self.assert_reported(found, "lua/autorun/Missing End.lua", "small letters")
        self.assert_reported(found, "lua/entities/not_sent/", "no ENT:SpawnFunction")

    def test_gmod13_gamemode(self):
        found = problems(SAMPLES / "bad" / "gmod13_gamemode", "12")
        self.assert_reported(found, "info.txt", "gmod13_gamemode.txt is the GMod 13 name")
        self.assert_reported(found, "gamemode/cl_init.lua", "Missing")


class Gmod9(unittest.TestCase):
    def test_layout(self):
        found = {(p.level, p.file): p.message for p in problems(SAMPLES / "gmod9_bad", "9") if p.line == 0}
        for level, file, text in (
            ("WARNING", "ModInfo.txt", "info.txt is the name for GMod 10-12"),
            ("ERROR", "lua/autorun/", "lua/init/"),
            ("ERROR", "lua/entities/", "no scripted entities"),
            ("ERROR", "lua/init/init.lua", "file of the game itself"),
            ("ERROR", "lua/weapons/new_style/shared.lua", "GMod 10 layout"),
            ("WARNING", "lua/weapons/weapon_loose.lua", "Put it into a folder"),
            ("WARNING", "lua/weapons/sample_pack/weapon_wrong.lua", "Not set: getPrintName, getViewModel, getWorldModel"),
        ):
            with self.subTest(file=file):
                self.assertIn(text, found.get((level, file), "nothing reported"))

    def test_gmod9_code_is_wrong_on_later_versions(self):
        code = 'local a = _EntCreate( "prop_physics" )\n_phys.Wake( a )\nHookEvent( "eventPlayerSpawn", print )\nlocal v = vector3( 1, 2, 3 )'
        for target in ("v4", "11", "12"):
            messages = check_code(code, target)
            self.assertEqual(4, len(messages), messages)
            self.assertTrue(all("GMod 9 code" in m for m in messages), messages)
            self.assertIn("ents.Create( class )", messages[0])
        self.assertEqual([], check_code(code, "9"))
        self.assertIn("GMod 9 only", check_code("for k, v in things do end")[0])
        self.assertEqual([], check_code("for k, v in things do end", "9"))

    def test_weapon_without_a_clip(self):
        weapon = (TEMPLATES / "gmod9_template/lua/weapons/gmod9_template/weapon_template.lua").read_text(encoding="utf-8")
        name = "weapon_x.lua"
        self.assertEqual([], check_code(weapon, "9", name))
        found = check_code(weapon.replace("getMaxClipPrimary() return 18", "getMaxClipPrimary() return -1"), "9", name)
        self.assertEqual(1, len(found), found)
        self.assertIn("Clip size -1", found[0])

    def test_mod_info(self):
        def messages(text):
            with tempfile.TemporaryDirectory() as folder:
                (Path(folder) / "ModInfo.txt").write_text(text, encoding="utf-8")
                return [p.message for p in problems(Path(folder), "9")]

        self.assertEqual([], messages('// a comment\n"ModInfo"\n{\n\t"name"\t"X"\n\t"requires"\n\t{\n\t\t"gfc"\t"240"\n\t}\n}'))
        found = messages('"ModInfo"\n{\n\t"name"\t"X"\n\t"author"\t"Me"\n\t"up_date"\t"1"\n}')
        self.assertEqual(2, len(found), found)
        self.assertIn('Write "author_name"', found[0])
        self.assertIn("Leave it out", found[1])
        self.assertIn('"name" line is missing', messages('"ModInfo"\n{\n}')[0])
        for broken in ("", '"AddonInfo"\n{\n\t"name"\t"X"\n}', '"ModInfo"\n{\n\t"name"\t"X\n}'):
            self.assertIn("Not valid", messages(broken)[0])

    def test_short_path_of_a_weapon(self):
        """Real gamemodes write "my_pack/weapon_x" instead of "weapons/my_pack/weapon_x.lua"."""
        with tempfile.TemporaryDirectory() as folder:
            shutil.copytree(TEMPLATES / "gmod9_template", folder, dirs_exist_ok=True)
            script = Path(folder) / "lua/init/gmod9_template.lua"
            for path, wrong in {"weapons/gmod9_template/weapon_template.lua": 0, "gmod9_template/weapon_template": 0,
                                "weapons/gmod9_template/weapon_template": 0, "gmod9_template/weapon_other": 1}.items():
                script.write_text(f'_PlayerGiveSWEP( 1, "{path}" )', encoding="utf-8")
                self.assertEqual(wrong, len(problems(Path(folder), "9")), path)

    def test_mod_folder_with_a_later_target(self):
        found = problems(TEMPLATES / "gmod9_template", "12")
        self.assertTrue(any(p.file == "info.txt" and "ModInfo.txt is for GMod 9" in p.message for p in found))

    def test_silenced_line(self):
        self.assertEqual([], check_code("_EntMakeNice( 5 ) -- check: ok", "9"))

    def test_replacements_exist(self):
        """What the checker tells people to use must be in the name lists itself."""
        names = check_addon.load_names()
        known = set(names["functions"]) | set(names["helpers"]) | set(names["weapon_callbacks"]) | set(names["weapon_settings"])
        for old, _, _ in names["same_job"]:
            for name in re.findall(r"(_[A-Za-z][\w.]*)\(", old):
                self.assertIn(name, known)
        for new in names["old_names"].values():
            self.assertIn(new, known)


class Builds(unittest.TestCase):
    """The same code can be right on one old build and wrong on another."""

    def test_things_that_arrived_later(self):
        for code, build in {
            'datastream.Hook( "x", print )': 56,
            'self:DTVar( "Int", 0, "x" )': 72,
            "local a = LerpVector( 0.5, b, c )": 28,
            "local a = b | c": 28,
            "while true do continue end": 102,
            "local a = table.Random( b )": 59,
            'hook.Add( "PostDrawViewModel", "x", print )': 112,
        }.items():
            with self.subTest(code=code):
                self.assertEqual([], check_code(code, f"v{build}"))
                self.assertEqual(1, len(check_code(code, f"v{build - 1}")))

    def test_entity_self_before_v15(self):
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "lua/entities/x"
            script.mkdir(parents=True)
            (script / "init.lua").write_text("function ENT:Think() self:GetPos() self.Entity:GetPos() end")
            self.assertEqual(1, sum("self.Entity:GetPos" in p.message for p in problems(folder, "v14")))
            self.assertEqual(0, sum("self.Entity:GetPos" in p.message for p in problems(folder, "v15")))

    def test_weapon_self_before_v15(self):
        code = "function SWEP:Think() self:SetNetworkedInt( 'a', 1 ) self:TakePrimaryAmmo( 1 ) self.Weapon:Clip1() end"
        found = check_code(code, "v4")
        self.assertEqual(1, len(found), found)
        self.assertIn("self.Weapon:SetNetworkedInt", found[0])
        self.assertEqual([], check_code(code, "v15"))

    def test_can_attack_without_a_clip(self):
        clip = "SWEP.Primary.ClipSize = %s\nfunction SWEP:PrimaryAttack() if ( !self:CanPrimaryAttack() ) then return end end\n"
        found = check_code(clip % "-1")
        self.assertEqual(1, len(found), found)
        self.assertIn("always says no", found[0])
        self.assertEqual([], check_code(clip % "8"))
        self.assertEqual([], check_code(clip % "-1" + "function SWEP:CanPrimaryAttack() return true end"))
        self.assertEqual([], check_code("SWEP.Secondary.ClipSize = -1\n" + clip % "8"))

    def test_admin_only_false_is_harmless(self):
        self.assertIn("everyone could spawn", check_code("SWEP.AdminOnly = true")[0])
        self.assertIn("Leave it out", check_code("SWEP.AdminOnly = false")[0])

    def test_facts_from_the_game_files(self):
        self.assertEqual([], check_code("ENT.AdminOnly = true", "12"))  # the spawn code of v111 and v139 asks for it
        self.assertIn("nobody knows since when", check_code("ENT.AdminOnly = true", "v83")[0])
        self.assertEqual([], check_code("function TOOL:DrawToolScreen( w, h ) end", "12"))
        self.assertIn("nobody knows since when", check_code("function TOOL:DrawToolScreen( w, h ) end", "11")[0])
        self.assertIn("DrawToolScreen", check_code("function TOOL:RenderToolScreen() end", "12")[0])
        self.assertEqual([], check_code("notification.AddLegacy( 'a', 1, 2 )", "12"))
        self.assertIn("those of v139 do", check_code("notification.AddLegacy( 'a', 1, 2 )", "v111")[0])
        self.assertEqual([], check_code("file.CreateDir( 'my_mod' ) local a = AngleRand()", "v111"))

    def test_wiremod_is_optional(self):
        self.assertIn("nil without it", check_code('Wire_TriggerOutput( ent, "Out", 1 )')[0])
        self.assertEqual([], check_code('if ( Wire_TriggerOutput ) then\n\tWire_TriggerOutput( ent, "Out", 1 )\nend'))

    def test_numpad_takes_the_key_in_a_table(self):
        self.assertIn("{ key }", check_code("numpad.Activate( ply, 5 )")[0])
        self.assertEqual([], check_code("numpad.Activate( ply, nil, { 5 }, 1 )"))

    def test_accessor_functions_are_known(self):
        self.assertEqual([], check_code("AccessorFunc( PANEL, 'm_Big', 'Bigness' ) function PANEL:Init() self:SetBigness( 1 ) self:GetBigness() end"))
        self.assertEqual([], check_code("AccessorFuncNW( ENT, 'big', 'Bigness' ) function ENT:Think() self:SetBigness( 1 ) end"))

    def test_panels_take_a_colour_table(self):
        self.assertEqual([], check_code("function PANEL:Init() self:SetColor( Color( 1, 2, 3, 4 ) ) end"))
        self.assertEqual([], check_code("local l = vgui.Create( 'DLabel' ) l:SetColor( Color( 1, 2, 3, 4 ) )"))

    def test_entities_take_a_colour_table_on_the_last_builds(self):
        code = "function ENT:Think() self:SetColor( Color( 1, 2, 3, 4 ) ) end"
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "test.lua"
            path.write_text(code, encoding="utf-8")
            self.assertEqual([["ERROR"], ["ERROR"], ["WARNING"], ["WARNING"], [], []],
                             [[p.level for p in problems(path, build)] for build in ("v32", "v91", "v92", "v138", "v139", "12")])
        self.assertEqual(1, len(check_code("function ENT:Think() local r = self:GetColor().r end")))  # the other direction still gives four numbers

    def test_timer_that_runs_at_once(self):
        self.assertEqual(1, len(check_code("timer.Simple( 1, ent:Remove() )")))
        self.assertEqual(1, len(check_code("timer.Create( 'a', 1, 0, ent:Remove() )")))
        self.assertEqual([], check_code("timer.Create( 'a', 1, 0, Go, ply:EntIndex() ) timer.Simple( 1, Go, ( a == 1 ) )"))

    def test_addons_hold_lua_from_v4(self):
        self.assertIn("only from build v4", problems(TEMPLATES / "gmod10_template", "v3")[0].message)

    def test_isvalid_is_only_a_warning_before_v54(self):
        self.assertEqual([], check_code("if IsValid( a ) then end", "v54"))
        self.assertIn("a list from v37 does not have it", check_code("if IsValid( a ) then end", "v53")[0])

    def test_function_lists_from_inside_the_game(self):
        """A name without a changelog entry, but missing in a dated list, gives a warning up to that build."""
        for code, build in {
            "render.SetBlend( 1 )": 15,
            "a:PhysWake()": 15,
            "team.GetAllTeams()": 37,
            "SendUserMessage( 1 )": 37,
            "table.GetWinningKey( a )": 54,
            "TimedSin( 1, 2, 3, 4 )": 54,
        }.items():
            with self.subTest(code=code):
                self.assertEqual([], check_code(code, f"v{build + 1}"))
                self.assertIn(f"[LIST v{build}]", check_code(code, f"v{build}")[0])
        self.assertEqual([], check_code("a:TakeDamage( 1 )", "v15"))  # players already had it

    def test_function_lists_do_not_contradict_the_changelogs(self):
        names = json.loads((ROOT / "tools/data/old_api_names.json").read_text(encoding="utf-8"))
        for build in ("15", "33", "37", "54", "111"):
            for name in names["game_lists"][build]:
                self.assertNotIn(name, names["since"]["functions"])


class Reading(unittest.TestCase):
    def test_comments_and_strings_are_not_code(self):
        self.assertEqual([], check_code('-- net.Start()\n--[[ net.Start()\n ]]\n/* net.Start() */\n// net.Start()\nlocal a = "net.Start()"\nlocal b = [[ net.Start() ]]'))

    def test_line_numbers_after_long_comments(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.lua"
            path.write_text('--[[\n\n]]\nlocal a = [[\n]]\nnet.Start( "x" )\n')
            self.assertEqual([6], [p.line for p in problems(path, "12")])

    def test_silenced_line(self):
        self.assertEqual([], check_code('net.Start( "x" ) -- check: ok'))

    def test_names_the_addon_defines_itself(self):
        self.assertEqual([], check_code("local function istable( x ) end\nistable( 1 )"))
        self.assertEqual([], check_code("function MyThing( net ) net.Go() end"))
        self.assertEqual([], check_code("local bit = {}\nfunction bit.band( a, b ) end\nbit.band( 1, 2 )"))
        self.assertEqual([], check_code("function ENT:NetworkVar() end\nfunction ENT:Go() self:NetworkVar() end"))

    def test_block_balance(self):
        self.assertEqual([], check_code("for i = 1, 2 do if a then repeat b = 1 until c end end while a do local f = function() end end"))
        self.assertIn("never closed", check_code("if a then")[0])
        self.assertIn("does not match", check_code("if a then end end")[0])
        self.assertIn("never closed", check_code("a( { 1, 2 }")[0])

    def test_unfinished_code_is_no_problem(self):
        for code in ('x:NetworkVar( "String", )', "timer.Simple( , )", "hook.Add( ", "function", "function(", "x = y:GetColor( ,", "function ENT:NetworkVar(", 'umsg.PoolString( "', "--[[", "[==[ ]=]", "\"\\\n", ")))", "end end ("):
            with self.subTest(code=code):
                check_code(code)
                check_code(code, "9")

    def test_code_that_repeats_one_thing(self):
        """Somebody who wants to keep a program busy writes such files. Twice as much code may take twice as long, but not four times."""
        for piece, times, *target in (("[", 200_000), ("[[", 100_000), ("[=[", 100_000), ("--[[\n", 100_000), ("/*\n", 100_000), ('\\"', 100_000), ("\\'", 100_000), ("(", 100_000), ("f( ", 50_000),
                             ("timer.Simple( ", 20_000), ("x:SetColor( ", 20_000), ("function ", 50_000), ("function a( ", 20_000), ("AccessorFunc( ", 20_000), ("a, ", 50_000), ("( a, ", 50_000),
                             ("F%d() ", 50_000), ("x:F%d() ", 50_000), ("ACT_X%d ", 50_000), ("a b,", 50_000), ("a b,\n", 50_000), ("a,b.c,", 30_000),
                             ("local x%d = EffectData() y:SetColor( c ) ", 10_000), ("function SWEP.F%d() end self:GetPos() ", 10_000, "v10"),
                             ("a%d = 1 x.b = 1 z.b() ", 40_000, "9"), ('HookEvent( "eventPlayerSay", function() ', 10_000, "9")):
            with self.subTest(piece=piece):
                start = time.perf_counter()
                check_code("".join(piece.replace("%d", str(n)) for n in range(times)), *target)
                self.assertLess(time.perf_counter() - start, 15)

    def test_info_file_of_empty_lines(self):
        for name, target in (("info.txt", "12"), ("ModInfo.txt", "9")):
            for text in ("\n" * 300_000, " " * 300_000, '"' * 300_000, '"" ' * 100_000, "{" * 300_000, "}  " * 100_000 + "x"):
                with self.subTest(name=name, text=text[:3]), tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / name).write_text(text, encoding="utf-8")
                    start = time.perf_counter()
                    self.assertTrue(any("Not valid" in p.message for p in problems(folder, target)))
                    self.assertLess(time.perf_counter() - start, 5)

    def test_folder_with_the_name_of_a_script(self):
        with tempfile.TemporaryDirectory() as folder:
            for place in ("lua/x.lua", "lua/autorun/x.lua", "lua/weapons/x.lua", "lua/weapons/y/shared.lua", "lua/effects/x.lua"):
                (Path(folder) / place).mkdir(parents=True)
            (Path(folder) / "lua/autorun/x.lua/in_it.lua").write_text("SomethingUnknown()")
            for target in ("9", "10", "12"):
                self.assertTrue(any(p.file == "lua/autorun/x.lua/in_it.lua" for p in problems(folder, target)), target)

    def test_it_looks_only_into_the_addon(self):
        r"""\\name\folder is a place on the computer with that name, and Windows tells that computer who asks. Some versions of Python stop at very long names."""
        calls = ('include( "%s" )', 'AddCSLuaFile( "%s" )', '_OpenScript( "%s" )', '_PlayerGiveSWEP( 1, "%s" )')
        asked, isfile = [], os.path.isfile
        with tempfile.TemporaryDirectory() as folder:
            script = Path(folder) / "lua/init/x.lua"
            script.parent.mkdir(parents=True)
            script.write_text("\n".join(call % path for call in calls for path in ("//name/x.lua", r"\\\\name\\x.lua", "x" * 5000)))
            with mock.patch("os.path.isfile", lambda path: asked.append(Path(path)) or Path(folder) in (Path(path), *Path(path).parents) and isfile(path)):
                for target, text in ("9", "is not in this add-on"), ("12", "no such file in this add-on"):
                    self.assertEqual(6, sum(text in p.message for p in problems(folder, target)))
        self.assertGreater(len(asked), 18)
        self.assertEqual([], [p for p in asked if Path(folder) not in (p, *p.parents)])

    def test_long_names_and_long_lists_are_cut(self):
        found = check_code("X" * 100_000 + "()")
        self.assertEqual(1, len(found))
        self.assertLess(len(found[0]), 2100)
        self.assertIn("XXX ... XXX", found[0])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.lua"
            path.write_text("".join(f"F{n}()\n" for n in range(check_addon.MOST_PROBLEMS + 1)))
            found = problems(path, "12")
            self.assertEqual(check_addon.MOST_PROBLEMS + 1, len(found))
            self.assertIn("The rest is not in this list", found[-1].message)

    def test_same_name_different_values(self):
        for code, text in {
            "local c = ent:GetColor()": "only the red part",
            'local m = Material( "x" )\nm:SetFloat( "$alpha", 1 )': "SetMaterialFloat",
            "local fx = EffectData()\nfx:SetAngles( a )": "SetAngle,",
            "local p = ent:GetPhysicsObject()\np:SetAngles( a )": "SetAngle(",
            'surface.CreateFont( "X", { size = 5 } )': "CreateFont takes separate values",
        }.items():
            with self.subTest(code=code):
                found = check_code(code)
                self.assertEqual(1, len(found), found)
                self.assertIn(text, found[0])

    def test_correct_old_calls_stay_quiet(self):
        for code in (
            "ent:SetColor( 255, 0, 0, 255 )",
            "local r, g, b, a = ent:GetColor()",
            "ent:SetModelScale( Vector( 2, 2, 2 ) )",
            "phys:SetAngle( Angle( 0, 0, 0 ) )",
            "ent:SetAngles( Angle( 0, 0, 0 ) )",
            'local list = file.Find( "x/*.txt" )',
            'local text = file.Read( "lua/x.lua", true )',
            "timer.Simple( 1, function() Msg( 1 ) end )",
            "timer.Simple( 1, Msg, 1 )",
            'local a = Material( "sprites/light_glow02_add" )',
        ):
            with self.subTest(code=code):
                self.assertEqual([], check_code(code))


class Constants(unittest.TestCase):
    def setUp(self):
        self.seen = json.loads((ROOT / "tools/data/old_constants.json").read_text(encoding="utf-8"))["constants"]

    def test_the_list(self):
        for name in ("ACT_VM_RELOAD", "SOLID_VPHYSICS", "MOVETYPE_VPHYSICS"):
            self.assertRegex(self.seen[name], "^9 10 .*12$")
        for name in ("TEXT_ALIGN_CENTER", "DMG_BLAST", "IN_ATTACK", "SIMPLE_USE", "KEY_E", "HUD_PRINTTALK"):
            self.assertIn("12", self.seen[name].split())
        for name, seen in self.seen.items():
            self.assertRegex(seen, r"^(9 )?(10 )?(11 )?12$|^v\d+$|^wiki$", name)

    def test_it_agrees_with_the_gmod9_list(self):
        gmod9 = set(json.loads((ROOT / "tools/data/gmod9_api_names.json").read_text(encoding="utf-8"))["constants"])
        self.assertEqual([], [n for n, seen in self.seen.items() if ("9" in seen.split()) != (n in gmod9) and not seen.startswith("v")])

    def test_unknown_names_are_reported(self):
        found = check_code("if ( tr.MatType == MAT_ANTILON ) then return end")
        self.assertEqual(1, len(found), found)
        self.assertIn("Did you mean MAT_ANTLION?", found[0])
        self.assertEqual(1, len(check_code("self.Owner:SetAnimation( PLAYER_ATTACK2 )")))
        self.assertEqual(1, len(check_code("Msg( DMG_FIRE, 1 )")))  # a comma behind a name does not define it

    def test_names_that_are_fine(self):
        for code in (
            "self.Weapon:DefaultReload( ACT_VM_RELOAD )",
            "ACT_MY_OWN = 5\nMsg( ACT_MY_OWN )",
            "KEY_MINE, KEY_YOURS = 1, 2\nMsg( KEY_MINE, KEY_YOURS )",
            "local MASK_MINE = 5\nMsg( MASK_MINE )",
            "local a = { DMG_NAME = 1 }\nMsg( a.DMG_NAME )",
            "team.SetUp( TEAM_PIRATES, Name, Colour )",
            'Msg( "ACT_NOTHING" )',
        ):
            with self.subTest(code=code):
                self.assertEqual([], check_code(code))

    def test_names_with_a_date(self):
        self.assertEqual([], check_code("local a = RT_SIZE_DEFAULT", "v112"))
        self.assertIn("v112 changelog", check_code("local a = RT_SIZE_DEFAULT", "v111")[0])


class CommandLine(unittest.TestCase):
    def test_exit_codes(self):
        self.assertEqual(0, run(TEMPLATES / "gmod12_template", "--target", "12")[0])
        self.assertEqual(1, run(SAMPLES / "bad" / "gmod13_style_addon", "--target", "12")[0])
        self.assertEqual(2, run(TEMPLATES / "gmod12_template", "--target", "13")[0])
        self.assertEqual(2, run(TEMPLATES / "gmod12_template", "--target", "v143")[0])
        self.assertEqual(2, run(ROOT / "no such folder", "--target", "12")[0])

    def test_strict_fails_on_warnings(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "a.lua"
            path.write_text("SomethingUnknown()")
            self.assertEqual(0, run(path, "--target", "12")[0])
            self.assertEqual(1, run(path, "--target", "12", "--strict")[0])

    def test_folder_full_of_addons(self):
        code, text = run(SAMPLES / "good", "--target", "12")
        self.assertEqual(0, code)
        self.assertEqual(2, text.count("OK: 0 error(s), 0 warning(s)"))


class RuleData(unittest.TestCase):
    def test_rules_agree_with_the_old_name_list(self):
        """A rule may not call something 'GMod 13 only' when the old wiki lists it."""
        rules = json.loads((ROOT / "tools/data/api_rules.json").read_text(encoding="utf-8"))["rules"]
        names = json.loads((ROOT / "tools/data/old_api_names.json").read_text(encoding="utf-8"))
        old = {
            "library": set(names["libraries"]),
            "function": {f"{lib}.{f}" for lib, functions in names["libraries"].items() for f in functions},
            "global": set(names["globals"]),
            "method": {m for group in names["methods"].values() for m in group},
            "hook": {h for group in names["hooks"].values() for h in group},
        }
        seen = set()
        for rule in rules:
            self.assertTrue(rule["fix"] and rule["source"] and rule["names"], rule)
            for name in rule["names"]:
                self.assertNotIn((rule["kind"], name), seen)
                seen.add((rule["kind"], name))
                if rule.get("from") == check_addon.FIRST_GMOD13_BUILD:
                    self.assertNotIn(name, old.get(rule["kind"], ()), rule["kind"])


class Texts(unittest.TestCase):
    """Notes, instructions and the skill copies."""

    def test_links_and_paths_exist(self):
        for page in [ROOT / "README.md", ROOT / "AGENTS.md", *sorted((ROOT / "docs").glob("*.md"))]:
            text = page.read_text(encoding="utf-8")
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", text):
                self.assertTrue((page.parent / link).exists(), f"{page.name}: {link}")
            for path in re.findall(r"`((?:docs|templates|examples|tools|tests)[/\\][^`<*]+)`", text):
                self.assertTrue((ROOT / path.replace("\\", "/")).exists(), f"{page.name}: {path}")

    def test_every_source_tag_is_explained(self):
        explained = set(re.findall(r"^\| ([A-Z][A-Z0-9, ]*?)(?: vN)? \|", (ROOT / "docs/sources.md").read_text(encoding="utf-8"), re.M))
        explained = {tag for group in explained for tag in group.split(", ")} | {"unverified"}
        used = set()
        for path in [*(ROOT / "docs").glob("*.md"), ROOT / "tools/data/api_rules.json", *(ROOT / "tools").glob("*.py")]:
            text = path.read_text(encoding="utf-8")
            groups = re.findall(r"(?<!\w)\[([A-Z][A-Z0-9]*(?: v\d+)?(?:, (?:[A-Z][A-Z0-9]*(?: v\d+)?|unverified))*)\](?!\w)", text)
            groups += re.findall(r'"source": "([^"]+)"', text)
            used |= {re.sub(r" v[\dN]+$", "", tag) for group in groups for tag in group.split(", ")}
        self.assertEqual(set(), used - explained)


class Skill(unittest.TestCase):
    def test_copies_are_up_to_date(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            self.assertEqual(0, build_skill.main(["--check"]), "run tools/build_skill.py")
        self.assertEqual(2, out.getvalue().count("up to date"))

    def test_head_of_the_skill_file(self):
        for copy in build_skill.COPIES:
            text = (copy / "SKILL.md").read_text(encoding="utf-8")
            head = re.match(r'---\nname: ([a-z0-9-]{1,64})\ndescription: "([^"\n]{1,1024})"\n---\n', text)
            self.assertIsNotNone(head)
            self.assertEqual(copy.name, head.group(1))
            self.assertNotIn("only in this folder", text)
            self.assertNotRegex(text, r"[A-Z]:\\")  # no path of this PC

    def test_paths_in_the_skill_file_exist(self):
        for copy in build_skill.COPIES:
            text = (copy / "SKILL.md").read_text(encoding="utf-8")
            paths = re.findall(r"\b((?:docs|templates|examples|tools)/[\w./-]*\w)", text)
            self.assertGreater(len(paths), 15)
            for path in paths:
                self.assertTrue((copy / path).exists(), path)

    def test_checker_and_templates_work_from_the_skill_folder(self):
        for copy in build_skill.COPIES:
            for path, target in {
                "templates/gmod9_template": "9", "templates/gmod10_template": "v4", "templates/gmod11_template": "v33",
                "templates/gmod12_template": "v83", "examples/bounce_pad_kit": "12",
            }.items():
                with self.subTest(copy=copy.parent.parent.name, path=path):
                    result = subprocess.run([sys.executable, copy / "tools/check_addon.py", copy / path, "--target", target, "--strict"],
                                            cwd=tempfile.gettempdir(), capture_output=True, text=True)
                    self.assertEqual(0, result.returncode, result.stdout + result.stderr)
            self.assertEqual([], list(copy.rglob("__pycache__")))


if __name__ == "__main__":
    unittest.main()
