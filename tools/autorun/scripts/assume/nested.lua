#version 2

#include "probelog.lua"
#include "nested/outer.lua"

-- A14: nested/outer.lua includes "inner.lua", which only exists next to it.
ProbeLog.result("nested", "A14", NestedOuter ~= nil and NestedOuter.sawInner == true,
	"a nested include resolves relative to its own file and runs first (outer "
	.. tostring(NestedOuter ~= nil) .. ", inner seen " .. tostring(NestedOuter and NestedOuter.sawInner) .. ")")
