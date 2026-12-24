AddCSLuaFile( "shared.lua" )

SWEP.PrintName = "New Weapon"
SWEP.AdminOnly = true -- expect: AdminOnly
SWEP.UseHands = true -- expect: UseHands
SWEP.ViewModel = "models/weapons/c_pistol.mdl" -- expect: c_ view models

SWEP.Primary.ClipSize = -1

function SWEP:Initialize()
	self:SetHoldType( "pistol" ) -- expect: SetWeaponHoldType
end

function SWEP:PrimaryAttack()
	if ( !self:CanPrimaryAttack() ) then return end -- expect: always says no
	goto done -- expect: goto
	::done::
end
