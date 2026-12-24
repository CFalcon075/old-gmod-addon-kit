SWEP = {}
SWEP.PrintName = "Wrong" -- expect: the SWEP table came with GMod 10

function OnPrimaryAttack() -- expect: Write onPrimaryAttack
	AddTimer( 1, 1, _PlayerKill, Owner ) -- expect: weapon scripts do not have this helper
end

function getClassName() return "weapon_wrong" end
