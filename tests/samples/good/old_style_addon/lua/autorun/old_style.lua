-- Everything in this file is correct for GMod 12 (v83-v142). GMod 13 calls in comments must not be reported: net.Start( "x" )
/* util.AddNetworkString( "x" )
   file.Open( "x" ) */

if ( SERVER ) then

	AddCSLuaFile( "autorun/old_style.lua" )
	require( "datastream" )

	local text = "net.Start( 1 ) inside a string is only text"

	hook.Add( "PlayerInitialSpawn", "OldStyle.Hello", function( ply )
		umsg.Start( "OldStyle.Hello", ply )
			umsg.String( ply:Nick() )
			umsg.Long( #player.GetAll() )
		umsg.End()
		datastream.StreamToClients( ply, "OldStyle.Table", { text = text } )
	end )

	hook.Add( "EntityTakeDamage", "OldStyle.Damage", function( ent, inflictor, attacker, amount, dmginfo )
		if ( ent:IsPlayer() && amount > 100 ) then dmginfo:SetDamage( 100 ) end
	end )

	hook.Add( "AcceptStream", "OldStyle.Accept", function( ply, handler, id )
		return handler == "OldStyle.Save"
	end )

	datastream.Hook( "OldStyle.Save", function( ply, handler, id, encoded, decoded )
		file.Write( "old_style.txt", TableToKeyValues( decoded ) )
	end )

	local flags = 1 | 4
	if ( flags & 4 != 0 and file.Exists( "old_style.txt" ) ) then
		local saved = KeyValuesToTable( file.Read( "old_style.txt" ) )
		PrintTable( saved )
	end

	for k, name in pairs( file.Find( "old_style/*.txt" ) ) do
		if ( name == "skip.txt" ) then continue end
		Msg( name .. "\n" )
	end

	timer.Create( "OldStyle.Timer", 5, 0, function() Msg( "tick\n" ) end )
	if ( timer.IsTimer( "OldStyle.Timer" ) ) then timer.Destroy( "OldStyle.Timer" ) end

	return

end

require( "datastream" )

surface.CreateFont( "Arial", 24, 700, true, false, "OldStyleFont" )

usermessage.Hook( "OldStyle.Hello", function( um )
	chat.AddText( Color( 255, 255, 0 ), "Hello " .. um:ReadString() .. ", players: " .. um:ReadLong() )
end )

datastream.Hook( "OldStyle.Table", function( handler, id, encoded, decoded )
	Msg( decoded.text .. "\n" )
end )

concommand.Add( "old_style_menu", function()

	local frame = vgui.Create( "DFrame" )
	frame:SetSize( 300, 200 )
	frame:Center()
	frame:SetTitle( "Old style menu" )
	frame:MakePopup()

	local list = vgui.Create( "DMultiChoice", frame )
	list:SetPos( 10, 30 )
	list:SetSize( 200, 20 )
	list:AddChoice( "First" )

	local box = vgui.Create( "DPanel", frame )
	box:SetPos( 10, 60 )
	box.Paint = function( self )
		draw.RoundedBox( 4, 0, 0, self:GetWide(), self:GetTall(), Color( 0, 0, 0, 200 ) )
	end

end )
