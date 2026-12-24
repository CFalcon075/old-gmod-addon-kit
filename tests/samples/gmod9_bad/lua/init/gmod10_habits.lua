-- Code written with GMod 10 to 13 in mind. Every line with "expect" must be reported on GMod 9.
local list = { 1, 2, 3 }
for i = 1, #list do -- expect: # is not in Lua 5.0
	if i % 2 == 0 then -- expect: % is not in Lua 5.0
		continue -- expect: continue is not in Lua 5.0
	end
end
if list != nil then end -- expect: != is not in Lua 5.0
if !list then end -- expect: ! is not in Lua 5.0
if list && list then end -- expect: && is not in Lua 5.0
if list || list then end -- expect: || is not in Lua 5.0
// a comment -- expect: // is not plain Lua 5.0
local text = [=[ long ]=] -- expect: [=[ ]=] is not plain Lua 5.0

local function pass( ... )
	print( ... ) -- expect: use the table arg
end

for w in string.gmatch( "a b", "%a" ) do end -- expect: string.gfind
local n = math.Clamp( 5, 1, 3 ) -- expect: math.max( low
local s = ( "ABC" ):lower() -- expect: string.lower( text
local now = os.time() -- expect: removed the os library
local first = select( 1, 2 ) -- expect: select() is not in Lua 5.0

hook.Add( "PlayerSpawn", "x", pass ) -- expect: HookEvent( "eventPlayerSpawn"
timer.Simple( 1, pass ) -- expect: AddTimer( seconds
concommand.Add( "x", pass ) -- expect: CONCOMMAND
local prop = ents.Create( "prop_physics" ) -- expect: _EntCreate( class )
prop:SetPos( Vector( 0, 0, 0 ) ) -- expect: _EntSetPos( id, pos )
prop:SetMoveType( 6 ) -- expect: _EntSetMoveType( entity, type )
undo.Create( "x" ) -- expect: This kit knows no GMod 9 way
if ValidEntity( prop ) then end -- expect: _EntExists( id )
include( "shared.lua" ) -- expect: _OpenScript( path )

_entcreate( "prop_physics" ) -- expect: Write _EntCreate
_EntMakeNice( 5 ) -- expect: not in the GMod 9 function list
_PhysSetMass( 5, 10 ) -- expect: Use _phys.SetMass
_PlayerFreeze( 1 ) -- expect: _PlayerFreeze takes
_PlayerInfo( 1, "steamid" ) -- expect: does not know "steamid"
_EntSetModel( 5, "models/props_junk/wood_crate001a.mdl" ) -- expect: _EntPrecacheModel
_ServerCommand( "say hi" ) -- expect: must end with \n
_EntSetSolid( 5, SOLID_NICE ) -- expect: SOLID_NICE: this constant

HookEvent( "PlayerSpawn", pass ) -- expect: not in the GMod 9 event list
HookEvent( "eventplayersay", pass ) -- expect: Write "eventPlayerSay"
HookEvent( "eventPlayerSpawnProp", function( playerid, prop ) return false end ) -- expect: ignores what your function returns
AddTimer( 5, 1, pass() ) -- expect: looks like a call
_OpenScript( "lua/other.lua" ) -- expect: the path starts below lua/
_OpenScript( "other.lua" ) -- expect: is not in this add-on
