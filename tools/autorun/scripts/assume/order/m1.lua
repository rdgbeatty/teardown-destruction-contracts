-- Nested include. Records whether its includer's earlier sibling (a.lua) ran first.
IncludeOrder = IncludeOrder or {}
IncludeOrder[#IncludeOrder + 1] = "m1"
OrderM1SawA = OrderA == true  -- check_globals: allow OrderA  (the A16 probe reads it on purpose)
