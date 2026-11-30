-- Includes m1.lua, like scripts/missions.lua includes mission files.
#include "m1.lua"

IncludeOrder = IncludeOrder or {}
IncludeOrder[#IncludeOrder + 1] = "manifest"
