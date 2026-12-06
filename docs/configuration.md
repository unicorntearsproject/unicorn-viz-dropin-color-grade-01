# color-grade-01 Configuration

Owner: Drop-in Maintainers
Status: active
Last updated: 2026-12-06

Keys live under `[color_grade]` in `config.toml`. All have safe defaults.

| Key | Type | Default | Notes |
| --- | --- | --- | --- |
| `enabled` | bool | `true` | Load the drop-in at all |
| `start_enabled` | bool | `false` | Apply the grade at boot; off by default since 0.10.0 (live toggle hotkey: see the `H` help overlay) |
| `intensity` | float | `0.85` | Blend against ungraded frame, `0–1` |
| `default_grade` | str | `random` | Built-in look name, LUT file stem, or `random`; a name that matches nothing logs a warning and starts on a random look |
| `lut_dir` | str | `assets/luts` | Directory of Adobe `.cube` 3D LUTs (relative to the install root, the folder holding `drop-ins/`) |

Built-in looks: `Neutral`, `Teal & Orange`, `Warm Sunset`, `Cool Night`,
`Noir`, `Vibrant Pop`, `Faded Film`, `Cyberpunk`, `Neon Rave`, `Acid Wash`.

LUTs: any `*.cube` file with a `LUT_3D_SIZE` header (red varies fastest, Adobe
order). 1D LUTs are rejected. Each LUT's file stem becomes its display name and
is appended to the look cycle after the built-ins.  `DOMAIN_MIN` /
`DOMAIN_MAX` (and `LUT_3D_INPUT_RANGE`) lines are ignored: every LUT is
applied as if its input domain were 0..1, so a LUT built for another domain
will look wrong.  A LUT whose GPU texture cannot be created is logged and
left out of the cycle.

Validation: `config_validator.py` flags non-boolean `enabled`/`start_enabled`,
out-of-range `intensity`, and non-string `lut_dir`/`default_grade`.

A documented copy lives in `config.full.example.toml`.
