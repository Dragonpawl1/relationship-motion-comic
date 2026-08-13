# Motion Rules v2 – Continuous Motion + Foley

Status: binding for future videos
Version: 2.0

## Core rule

Future Moki & Luma videos must feel like one internally flowing motion-comic rather than a slideshow of static panels. Camera zoom/pan alone does not count as character animation.

Every scene with an on-screen character should contain simple, coherent recurring movement such as breathing/idle movement, blinking, gaze changes, eye rolls, head turns, ear/tail movement, weight shifts, walking, sitting, leaning, cuddling, kissing, hugging, or small prop interaction.

At least one visible character-motion beat should normally occur every 1–3 seconds unless a deliberate emotional pause is required.

## Continuity

Each scene should define a start pose, action progression, secondary idle motion, and end pose. End poses should connect plausibly to the next beat. Preserve direction of travel, props, relative positions, outfits, lighting, and location continuity. Avoid unexplained teleporting or pose jumps.

## Interaction actions

### Kiss
A kiss must visibly contain approach/lean, contact, brief hold, and release/follow-through. Multiple kisses require separate contact/release beats. Use canonical Foley `kiss_soft_single` or `kiss_soft_multiple`, synchronized to visible contact. Do not use cartoon pops, squeaks, clicks, or exaggerated smacks for gentle kisses.

### Hug
A hug must visibly contain approach/open posture, contact, hold/compression, and optional release/cuddle adjustment. Use natural clothing/fabric compression (`hug_clothing_rustle`), not a generic whoosh or impact thud.

### Door
A closing door should show door travel followed by frame/latch engagement. Audio may include handle mechanics, material/hinge movement, frame contact and latch click where appropriate. Use `door_close_interior`; use `door_open_interior` for opening. Heavy slams are only valid when explicitly depicted.

### Walking
Walking is allowed and encouraged when it improves flow. Use a simple alternating gait with small body bob and optional arm/tail/ear secondary movement. Footstep audio must match pace and visible contacts rather than looping one identical sample mechanically.

## Small reactions

Blinking, eye rolls, gaze shifts and small head turns are preferred low-cost motion. Blinks and eye rolls are silent. Small head turns are normally silent. Never add cartoon swooshes, sparkle sounds or literal eyeball noises.

## Camera motion

Slow zoom, slow pan, motivated light shake and short fades/crossfades/cuts remain allowed, but are supporting motion. They do not satisfy the character-motion requirement by themselves when a character is visible.

## Foley library and mandatory 3x QA

Canonical Foley definitions live in `config/sfx-library.json`.

Every non-silent Foley asset must pass three independent listening checks before approval. Each pass must confirm semantic action match, natural realism, plausible transient/duration/timing, clean audio without clipping/artifacts, and compatibility with the music mix.

If any one of the three checks fails, reject the asset, replace or regenerate it, and restart the complete three-pass review from pass 1. Unapproved Foley must never be used in a production render.

## Synchronization

Foley is event-driven, not decorative. Trigger sound only when a visible action naturally causes sound. Target synchronization tolerance is ±120 ms. Do not place kiss audio before visible contact or latch audio before the door reaches the frame. Repeated visible actions require corresponding sound beats when those actions naturally make sound.

Music is a bed, not the foreground. Duck music slightly around important Foley so the sound remains audible without becoming exaggerated.

## Acceptance standard

A future video passes only when it reads as a flowing video, on-screen characters exhibit continuous or recurring simple movement, interaction actions complete their visible action arc, Foley matches the visible action, all non-silent Foley is approved after the full 3x QA cycle, dialogue remains readable, and character design remains canonical.
