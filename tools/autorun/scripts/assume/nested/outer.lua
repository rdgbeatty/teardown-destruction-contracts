-- Included by ../nested.lua. Its own include is relative to this folder.
#include "inner.lua"

NestedOuter = { sawInner = NestedInner ~= nil and NestedInner.ok == true }
