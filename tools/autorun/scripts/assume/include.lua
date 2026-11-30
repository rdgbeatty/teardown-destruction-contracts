#version 2

#include "probelog.lua"
#include "include_target.lua"

-- These lines run at the top level of the includer's chunk, after the includes.
-- check_globals: allow hidden  (A2 expects it to be nil here)
ProbeLog.result("include", "A3", IncludeTarget ~= nil,
	"an included file has run before the includer's top-level code")
ProbeLog.result("include", "A2", hidden == nil,
	"a top-level local in an included file is invisible to the includer (hidden = " .. tostring(hidden) .. ")")
