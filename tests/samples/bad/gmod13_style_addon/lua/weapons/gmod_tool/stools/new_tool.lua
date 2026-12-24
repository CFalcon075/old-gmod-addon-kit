TOOL.Category = "New"
TOOL.Name = "#tool.new_tool.name" -- expect: Tool_<mode>_name

if ( CLIENT ) then
	language.Add( "tool.new_tool.name", "New Tool" ) -- expect: Tool_<mode>_name
end

function TOOL:RenderToolScreen() -- expect: DrawToolScreen
end
