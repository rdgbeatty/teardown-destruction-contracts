# Career economy (A100 to A109)

What the economy ([design](../ECONOMY.md)) relies on that no probe or game run
has shown yet. Everything here was built and tested offline on 2026-12-15
against the mocked engine only.

| ID | Assumption | Status | Evidence | Test | Relied on by |
| --- | --- | --- | --- | --- | --- |
| A100 | Setting `game.tool.<id>.ammo` and `game.tool.<id>.ammo.max` (server, synced) to the bought capacity at `server.init`, before any player is equipped, makes the tool's carry limit and HUD maximum that capacity for every player, host and guests, so `SetToolAmmo` up to it sticks. | Supported | stock `ui/terminal.lua` (upgrade purchase) and `script/toolutilities.lua` set both keys the same way | disposable profile: buy one fuel step, start job 3, expect 30 fuel; in co-op the guest's torch shows a 30 maximum | `Supplies.prepareKit`, the whole shop |
| A101 | `UiText` and `UiTextButton` translate a string that is exactly a `loc@` key (tool and upgrade names in the shop list), as the office already relies on for rank names. Concatenated strings are not translated, so the shop never concatenates a `loc@` key. | Supported | the HQ header has shown `loc@RANK_NAME_*` rank names through `UiText` | look at the Equipment tab: tool and upgrade names read as words, not keys | `OfficeUi.drawShop` |
| A102 | A nested table in `shared.result` (none is used: the receipt is flat numbers and one string) and the per-player `shared.shopViewers[player] = { row, quote }` reach every client like `shared.inboxViewers`. | Supported | `shared.awards` (nested) already reaches clients | co-op: the guest sees their own Equipment selection | co-op shop view |
| A103 | A version 1 screen script's `draw` runs about once per rendered frame while visible, so 180 frames of waiting for a purchase answer is a few seconds. (No `GetTime` in the screen: it is not known to exist there.) | Supported | the terminal already redraws its focus state every frame | buy once in solo; the button returns after the answer | `OfficeUi.shopAction` |
