-- Deliberately wrong for GMod 10-12. Each "expect" comment names the report that must appear on that line.
util.AddNetworkString( "New.Hello" ) -- expect: util.AddNetworkString

hook.Add( "PlayerInitialSpawn", "New.Hello", function( ply )
	net.Start( "New.Hello" ) -- expect: net.Start
		net.WriteString( ply:Nick() ) -- expect: net.WriteString
	net.Send( ply ) -- expect: net.Send
	print( ply:SteamID64() ) -- expect: SteamID64
end )

hook.Add( "EntityTakeDamage", "New.Damage", function( ent, dmginfo ) -- expect: EntityTakeDamage gets
	dmginfo:ScaleDamage( 0.5 )
end )

hook.Add( "PlayerButtonDown", "New.Button", function( ply, button ) end ) -- expect: PlayerButtonDown

local files, folders = file.Find( "new/*", "DATA" ) -- expect: file.Find
local text = file.Read( "new.txt", "DATA" ) -- expect: file.Read
local data = util.JSONToTable( text ) -- expect: util.JSONToTable
if ( istable( data ) ) then return end -- expect: istable

if ( game.SinglePlayer() ) then return end -- expect: SinglePlayer()
if ( timer.Exists( "New.Timer" ) ) then return end -- expect: timer.IsTimer
timer.Simple( 1, print( "now" ) ) -- expect: looks like a call
http.Fetch( "http://example.com", function( body ) end ) -- expect: http.Get
sound.Play( "buttons/button14.wav", Vector( 0, 0, 0 ) ) -- expect: WorldSound
NoSuchFunctionAnywhere( 1 ) -- expect: not in the GMod 10-12 function list
player.GetAll()[ 1 ]:NoSuchMethodAnywhere() -- expect: not in the GMod 10-12 function list
util.NoSuchFunction() -- expect: not in the GMod 10-12 list
local flags = bit.band( 5, 4 ) -- expect: bit.band
