-- Condition kind manifest: one file per kind. Requires objectives.lua to be
-- included first. See objectives.lua for the kind interface. measure.lua is the
-- zone measurement the height, lane and footprint kinds share.

#include "measure.lua"
#include "conditions/height.lua"
#include "conditions/lane.lua"
#include "conditions/seal.lua"
#include "conditions/fire.lua"
#include "conditions/footprint.lua"
#include "conditions/deliver.lua"
#include "conditions/bays.lua"
#include "conditions/seededfire.lua"
#include "conditions/circuit.lua"
