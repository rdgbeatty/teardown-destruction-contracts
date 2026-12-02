-- Every condition summary of one contract's awards, joined with "|".
local id = ...
local lines = {}
for _, award in ipairs(Contracts.catalog[id].awards) do
	for _, condition in ipairs(award.conditions) do lines[#lines + 1] = Objectives.summary(condition) end
end
return table.concat(lines, "|")
