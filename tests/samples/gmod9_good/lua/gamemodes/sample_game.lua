-- A small gamemode: only the functions that change are written again.
function gamerulesStartMap()
	_TeamSetName( TEAM_BLUE, "Runners" )
	PlayerFreezeAll( false )
end

function GiveDefaultItems( userid )
	_PlayerGiveItem( userid, "weapon_crowbar" )
end

function PickDefaultSpawnTeam( userid )
	_PlayerChangeTeam( userid, TEAM_BLUE )
	return true
end

function canPlayerHaveItem( playerid, itemname )
	return itemname ~= "weapon_rpg"
end
