#version 2


#include "probelog.lua"
#include "order/a.lua"
#include "order/manifest.lua"

-- A16: a nested include (m1, inside manifest) runs after the includer's earlier
-- sibling include (a), with only mod includes.
IncludeOrder = IncludeOrder or {}
IncludeOrder[#IncludeOrder + 1] = "entry"
ProbeLog.result("order_plain", "A16", OrderM1SawA == true,
	"nested include runs after earlier siblings, with only mod includes (order " .. table.concat(IncludeOrder, ",") .. ")")
