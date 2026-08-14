# Moki & Luma audio library audit

## Decision

- The three v2 music masters remain approved as the current brand direction:
  - `01_everyday_bounce_brand_v2.wav`
  - `02_romantic_glow_brand_v2.wav`
  - `03_cute_tension_brand_v2.wav`
- Every effect from `moki_luma_sfx_v1`, Audio Review v1 and Audio Review v2 is quarantined.
- No effect is considered production-approved solely because it passes codec, peak, spectrum or mono checks.
- The renderer must never infer effects from story prose.

## Why the effects were rejected

The existing effects were constructed from oscillators and filtered noise. That
can create technically valid audio but cannot reliably create recognisable Foley
such as lip contact, fabric contact, footsteps or a door. The failed kiss review
demonstrated that the former automated QA gates tested the file, not the meaning
of the sound.

## Required v3 sources

Every new effect must use one of these source types:

- `recorded_foley`
- `generated_foley`

It must then receive a human `approved` review status and confirmed usage rights.
Pure oscillator/noise recipes are not valid sources for production effects.

## Explicit variants

Repeated visible actions are complete reviewed sequences, not repeated copies of
one file. The initial contract supports:

| Visible action | Variant | Required action count |
|---|---|---:|
| One soft kiss | `kiss_single_soft` | 1 |
| Two soft kisses | `kiss_double_soft` | 2 |
| Three playful kisses | `kiss_triple_playful` | 3 |
| Four quick kisses | `kiss_flurry_four` | 4 |
| Five quick kisses | `kiss_flurry_five` | 5 |
| One long romantic kiss | `kiss_long_romantic` | 1 |
| Two soft paw steps | `paw_steps_two_soft` | 2 |
| Four soft paw steps | `paw_steps_four_soft` | 4 |
| Two soft stomps | `stomp_pair_soft` | 2 |

The renderer rejects a cue when its declared `action_count` does not match its
variant.

## Scene rules

- Background music may run throughout the video.
- A scene may contain multiple cues only when it contains multiple visible,
  separately timed actions.
- A thought bubble or eye movement alone receives no generic thinking sound.
- Waiting can use foot tapping, fabric movement or another real visible action.
- Every cue is supplied explicitly with scene, time, variant, asset, source type,
  rights status, review status and volume.
- The legacy public effect endpoint returns `410` and cannot serve old effects.

## Approval gate

1. Confirm source and usage rights.
2. Confirm that listeners identify the sound without being told its label.
3. Check it against the visible movement in a complete video mix.
4. Check phone speaker, headphones, clipping and music masking.
5. Mark the exact asset and variant `approved` only after human review.

