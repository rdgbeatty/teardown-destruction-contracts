#version 2

#include "game.lua"
#include "probelog.lua"
#include "order/a.lua"
#include "order/manifest.lua"

-- A16b: a nested include (m1, inside manifest) runs after the includer's earlier
-- sibling include (a), after a stock nested include (game.lua) comes first.
IncludeOrder = IncludeOrder or {}
IncludeOrder[#IncludeOrder + 1] = "entry"
ProbeLog.result("order_stock", "A16b", OrderM1SawA == true,
	"nested include runs after earlier siblings, after a stock nested include (game.lua) comes first (order " .. table.concat(IncludeOrder, ",") .. ")")
