AddCSLuaFile() -- expect: AddCSLuaFile()

ENT.Type = "anim"
ENT.Base = "base_gmodentity"
ENT.Spawnable = true
ENT.AdminOnly = true

function ENT:SetupDataTables()
	self:NetworkVar( "Int", 0, "Uses" ) -- expect: DTVar
end

function ENT:SpawnFunction( ply, tr, ClassName ) -- expect: SpawnFunction
	local ent = ents.Create( ClassName )
	ent:SetColor( Color( 255, 0, 0 ) ) // works on v139 too
	ent:SetModelScale( 2, 0 ) -- expect: SetModelScale
	print( ent:GetColor().r ) -- expect: GetColor()
	local phys = ent:GetPhysicsObject()
	phys:SetAngles( Angle( 0, 0, 0 ) ) -- expect: SetAngle(
	return ent
end
