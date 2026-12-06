# color-grade-01 Operations

Owner: Drop-in Maintainers
Status: active
Last updated: 2026-12-06

## Purpose

Apply a global colour grade (procedural look or 3D LUT) to the final frame as a
persistent pass in the global post-FX chain.

## Lifecycle

- Loaded by `app.py` during GL setup (after postfx) when the drop-in is present.
- Registered as the `color_grade` subsystem + key handler.
- Driven each frame via `App._apply_post_chain` when `is_active()` is true.
- Released via `destroy()` at shutdown.

## Live operation

Toggle the grade, cycle looks/LUTs forward/back and nudge the intensity from
the hotkeys listed in the in-app help overlay (`H`; the drop-in's
`HELP_ENTRIES` is the only place they are documented) or from the Color Grade
panel on the Control Room FX page.

The pass is skipped (no GPU cost) when disabled, when intensity is 0, or when
the active look is `Neutral`.
