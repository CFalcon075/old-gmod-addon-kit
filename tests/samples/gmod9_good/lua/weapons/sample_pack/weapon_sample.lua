-- A short weapon. Settings that are not here come from base.lua.
function onInit() _SWEPSetSound( MyIndex, "single_shot", "Weapon_357.Single" ) end

function onPrimaryAttack()
	_RunString( "sample.points[" .. Owner .. "] = 1" ) -- runs in the main script
	_SWEPUseAmmo( MyIndex, 0, 1 )
end

function onReload() return true end

function getClassName() return "weapon_sample" end
function getPrintName() return "Sample" end
function getViewModel() return "models/weapons/v_357.mdl" end
function getWorldModel() return "models/weapons/w_357.mdl" end
function getBulletSpread() return vector3( 0.01, 0.01, 0.01 ) end
