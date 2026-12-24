-- Correct GMod 9 code. The checker must not report anything here.
sample = sample or {}
sample.points = {}

function sample.count( ... )
	local total = 0
	for i = 1, arg.n do total = total + arg[i] end
	return total, unpack( arg )
end

local Counter = { value = 0 }
function Counter:Add( n ) self.value = self.value + n end
Counter:Add( 2 ) -- own tables may have functions

for name, value in Counter do Msg( name .. "\n" ) end -- works in Lua 5.0

local spawned = HookEvent( "eventPlayerPropSpawned", function( playerid, propid )
	if not _phys.HasPhysics( propid ) then return end -- an empty return is fine
	_phys.SetMass( propid, math.mod( propid, 5 ) + 10 )
	_EntFire( propid, "color", "255 0 0", 0 )
end )

HookEvent( "eventPlayerSay", function( userid, text, team )
	local _, _, word = string.find( string.lower( text ), "points (%w+)" )
	if word then _PrintMessageAll( HUD_PRINTTALK, word .. "\n" ) end
end )

local old_say = eventPlayerSay
function eventPlayerSay( userid, text, team )
	if string.len( text ) > 200 then return "" end
	return old_say( userid, text, team )
end

CONCOMMAND( "sample_stop", function( playerid, args )
	UnHookEvent( spawned )
	for part in string.gfind( args, "[^ ]+" ) do _Msg( part ) end
	_ServerCommand( "say stopped\n" )
end )

AddTimer( 5, 0, sample.count, 1, 2, 3 )
AddThinkFunction( function() end )

AllPlayers( function( playerid )
	_PlayerOption( playerid, "sample_answer", 10 )
	PlayerLookTrace( playerid, 4096 )
	if _TraceHit() then _EntSetPos( playerid, vecAdd( _TraceEndPos(), vector3( 0, 0, 10 ) ) ) end
end )

function sample_answer( playerid, number, seconds )
	_PlayerGiveSWEP( playerid, "weapons/sample_pack/weapon_sample.lua" )
end
