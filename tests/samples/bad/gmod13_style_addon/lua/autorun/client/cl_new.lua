surface.CreateFont( "NewFont", { font = "Arial", size = 24 } ) -- expect: surface.CreateFont

net.Receive( "New.Hello", function() end ) -- expect: net.Receive

hook.Add( "PreDrawHalos", "New.Halo", function() -- expect: PreDrawHalos
	halo.Add( ents.GetAll(), Color( 255, 0, 0 ) ) -- expect: halo.Add
end )

local icon = Material( "icon16/star.png", "smooth" ) -- expect: PNG

local panel = vgui.Create( "DPanel" )
panel.Paint = function( self, w, h ) -- expect: Paint gets only the panel
	draw.RoundedBox( 4, 0, 0, w, h, Color( 0, 0, 0 ) )
end

local page = vgui.Create( "DHTML" ) -- expect: DHTML
local list = vgui.Create( "DComboBox" ) -- expect: DMultiChoice
MsgC( Color( 255, 0, 0 ), "red" ) -- expect: MsgC
