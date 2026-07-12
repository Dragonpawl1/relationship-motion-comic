# Decision Log – Moki & Luma

Status: configured
Version: 2.5
Last structural update: WP04

## Purpose

This document records the binding project decisions for phase 1 of the Moki & Luma relationship-motion-comic system.

All prompts, database structures, assets, templates, and workflows must remain consistent with these decisions.

Material changes require a new documented decision entry.

---

## Decision 001 – Project Strategy

The project begins with a cheap and fully functional phase 1.

Phase 1 priorities:

1. low implementation effort
2. low operating cost
3. reliable automated production
4. sufficient visual quality
5. validation of the content format
6. later scalability

Advanced functionality is introduced only after phase 1 has been validated.

---

## Decision 002 – Working Channel Identity

The working channel and couple name is:

Moki & Luma

Before public launch, the following must be checked:

- social-media handle availability
- trademark conflicts
- similar existing character brands
- domain availability
- risk of confusion with existing formats

Until this review is complete, Moki & Luma is treated as a working brand name.

---

## Decision 003 – Character IDs

Moki:

- display name: Moki
- internal ID: cat_moki_01

Luma:

- display name: Luma
- internal ID: cat_luma_01

Deprecated IDs:

- cat_male_01
- cat_female_01

---

## Decision 004 – Character Type

Moki and Luma are clearly adult anthropomorphic cats.

They are:

- established romantic partners
- mutually attracted to each other
- emotionally safe with each other
- familiar with each other's habits
- playful and affectionate
- capable of light conflict without cruelty

Neither character may appear underage.

---

## Decision 005 – Character Design

Moki:

- vivid warm amber-orange fur
- slightly broader body proportions
- large amber-brown eyes
- caring and playfully confused personality

Luma:

- warm soft ivory fur
- slightly smaller body proportions
- large soft-green eyes
- expressive, cheeky, and slightly dramatic personality

Character design must remain consistent across all assets.

---

## Decision 006 – Outfit System

Moki phase 1 outfits:

- standard: blue_hoodie_neutral_trousers
- sleepwear: dark_blue_pajama_shirt
- bathroom: blue_waist_towel

Luma phase 1 outfits:

- standard: pink_hoodie_neutral_trousers
- sleepwear: soft_pink_pajama_shirt
- bathroom: soft_pink_chest_towel

Additional outfit categories are not allowed in phase 1 without a new decision.

---

## Decision 007 – Language

The primary content language is English.

Dialogue must use:

- simple international English
- short sentences
- mobile-readable wording
- minimal regional slang
- no unnecessarily complex vocabulary

Captions and hashtags are also produced in English.

---

## Decision 008 – Target Market

The target market is international.

The primary audience is:

- age 18 to 34
- viewers interested in relationship humor
- viewers who recognize familiar couple situations
- viewers likely to share relatable content

The desired audience reaction is:

"That is exactly us."

---

## Decision 009 – Publishing Platforms

Phase 1 publishing targets:

- TikTok
- Instagram Reels
- YouTube Shorts

Automatic public publishing remains disabled during development.

Development videos must initially be:

- private
- unlisted
- or manually reviewed

---

## Decision 010 – Phase 1 Tool Stack

The phase 1 stack is:

- workflow automation: Make
- story generation: OpenAI API
- database: Supabase
- asset storage: Supabase Storage
- video rendering: JSON2Video
- publishing gateway: Zernio
- documentation and version control: GitHub

Not included in phase 1:

- Flowise
- Langflow
- custom FFmpeg renderer
- custom Remotion renderer

---

## Decision 011 – Video Format

Each video uses:

- vertical 9:16 format
- 1080 × 1920 resolution
- 22 to 32 seconds
- 3 to 5 scenes
- 4 scenes by default
- speech bubbles
- no voice-over in phase 1
- one commercially licensed background loop

Target scene-count distribution:

- 3 scenes: approximately 10%
- 4 scenes: approximately 80%
- 5 scenes: approximately 10%

---

## Decision 012 – Content Distribution

The target distribution is evaluated across a rolling window of 10 videos.

Target mix:

- 4 sweet everyday stories
- 3 cheeky romantic stories
- 3 light misunderstanding stories

Conflict is not required in every story.

---

## Decision 013 – Sweet Everyday Content

Sweet everyday stories focus on recognizable relationship behavior.

Examples:

- stealing food
- stealing the blanket
- stealing a hoodie
- cuddling
- falling asleep quickly
- choosing music in the car
- disagreeing about room temperature
- distracting each other while cooking
- taking bad photos
- asking for attention
- sharing food
- bringing coffee
- taking over the bed

These stories do not require conflict.

---

## Decision 014 – Cheeky Romantic Content

Cheeky romantic stories may contain playful adult attraction.

Allowed examples:

- being caught staring
- bringing a towel
- playful changing situations
- flirting before bed
- teasing about clothing
- interrupted kisses
- hiding under a blanket
- playful bathroom moments
- affectionate distraction
- suggestive but non-explicit dialogue

Cheeky content must remain:

- clearly adult
- consensual
- mutual
- affectionate
- humorous
- non-explicit
- platform-appropriate

---

## Decision 015 – Light Misunderstanding Content

Light misunderstandings may be used in approximately three out of ten videos.

Allowed examples:

- Luma being angry because of a dream
- an innocent message being misunderstood
- harmless jealousy
- a forgotten small promise
- a hidden surprise
- a misunderstood phone notification
- a mistaken assumption
- an unexplained smile

Every misunderstanding must resolve quickly and positively.

Confirmed cheating is not allowed.

---

## Decision 016 – Ending Rule

Every story ends in an emotionally positive state.

Required final emotional states:

- affectionate
- playful
- safe
- connected

Allowed endings:

- kiss
- hug
- cuddle
- shared laughter
- cheeky reply
- playful comeback
- affectionate smile
- apology and hug
- romantic reveal
- mutual blushing
- emotional reassurance
- falling asleep together

Not allowed:

- breakup
- abandonment
- unresolved conflict
- humiliation
- emotional punishment
- dark ending
- confirmed cheating

---

## Decision 017 – Dialogue Rules

Dialogue must:

- be written in English
- normally use one speech bubble per scene
- use no more than two speech bubbles per scene
- preferably contain 3 to 12 words per bubble
- remain easy to read on mobile
- sound natural for an established couple
- avoid long explanations
- avoid cruel insults
- avoid explicit sexual wording

Dialogue readability has priority over animation.

---

## Decision 018 – Historical Visual Direction

The project originally evaluated a stylized 3D editorial-comic direction.

Historical style identifiers included:

- original_stylized_3d_editorial_comic
- soft_editorial_3d
- clean_graphic_3d
- warm_cinematic_3d
- soft_storybook_3d

This direction was superseded by Decision 029.

These identifiers must not be used for new production assets.

---

## Decision 019 – Phase 1 Locations

Allowed phase 1 locations:

- bedroom
- living_room
- kitchen
- car
- bathroom

New locations require a documented decision and corresponding asset expansion.

---

## Decision 020 – Motion Complexity

Phase 1 scenes are predominantly static or lightly animated.

Standard movement may include:

- static
- slow zoom
- slow pan
- short reaction shake
- simple fade
- simple crossfade

Optional environmental movement may include:

- bathroom steam
- kitchen steam
- moving car background
- subtle car bounce
- television or screen glow
- small blanket overlay

Optional character movement may only use prepared frame sequences.

Examples:

- kiss sequence
- hug sequence
- embarrassed reaction
- surprised reaction
- playful lean
- blanket pull

---

## Decision 021 – Motion Restrictions

Phase 1 excludes:

- character rigging
- skeletal animation
- walking cycles
- running
- dancing
- full lip synchronization
- complex body movement
- cinematic camera movement
- complex paw movement
- detailed undressing animation
- detailed shower animation
- complex clothing simulation
- complex fur simulation
- multi-character choreography

The renderer must not invent missing character movement.

---

## Decision 022 – Motion Fallback

If a prepared motion asset does not exist, the system uses:

1. static
2. slow_zoom_in
3. slow_zoom_out

Missing animation must not stop production when a suitable static asset exists.

---

## Decision 023 – Intimacy Boundaries

Allowed:

- kissing
- hugging
- cuddling
- blushing
- playful staring
- towels
- pajamas
- blankets
- bathroom steam
- implied changing behind a door or frame
- suggestive but non-explicit dialogue
- mutual teasing

Not allowed:

- visible nudity
- visible intimate body details
- explicit sexual acts
- explicit sexual dialogue
- coercion
- non-consensual behavior
- serious voyeurism
- fear-based intimacy
- underage-looking characters

---

## Decision 024 – Content Safety

The system must not generate:

- real persons
- minors
- underage-looking characters
- violence
- abuse
- stalking
- confirmed cheating
- toxic relationship glorification
- explicit sexual content
- self-harm
- hate content
- medical claims
- dangerous challenges
- dark endings
- unresolved conflicts

---

## Decision 025 – Music

Phase 1 uses:

- one commercially licensed background loop
- no dependency on TikTok or Instagram music libraries
- no unverified copyrighted audio
- no music that interferes with dialogue readability

Optional sound effects may be introduced later.

---

## Decision 026 – Development Publishing Safety

Automatic public publishing is disabled during development.

The system must not publicly publish test videos until:

- story output has been validated
- asset selection has been validated
- speech bubbles are readable
- the video has been reviewed
- publishing has been tested privately or as unlisted
- duplicate-post protection exists

---

## Decision 027 – System Priorities

The binding priority order is:

1. consistency over complexity
2. automation over manual work
3. scalability over one perfect video
4. relatability over complicated storytelling
5. readability over motion
6. reliability over additional features
7. validation before scaling

---

## Decision 028 – Change Management

Future material changes must include:

- a new decision number
- the implementation phase
- the previous state
- the new state
- the reason for the change
- the affected files
- the affected tools or workflows

This prevents configuration drift between documentation, Supabase, Make, OpenAI prompts, and JSON2Video templates.

---

## Decision 029 – Visual Style Change

Implementation phase:

WP03

Previous state:

The project used a stylized 3D editorial-comic direction.

New binding style ID:

bright_plain_comic_v1

The selected visual direction uses:

- bright plain digital comic illustration
- polished cartoon rendering
- clean readable outlines
- vivid saturated colors
- soft cel shading
- large expressive eyes
- warm simple backgrounds
- strong mobile readability
- clear emotional expressions
- simple compositions with speech-bubble space

Reason for the change:

The plain comic direction provides a better phase 1 balance between:

- visual sweetness
- color impact
- mobile readability
- emotional clarity
- repeatable character generation
- simple scene creation
- reusable static assets
- low animation complexity
- speech-bubble compatibility

Deprecated visual identifiers:

- original_stylized_3d_editorial_comic
- soft_editorial_3d
- clean_graphic_3d
- warm_cinematic_3d
- soft_storybook_3d

Historical documentation may retain these identifiers only when clearly marked as deprecated.

Production base images must contain:

- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no logos
- no watermarks
- no generated text

Speech bubbles and dialogue are added during video rendering.

---

## Decision 030 – Final Style and Outfit Synchronization

Implementation phase:

WP03

Binding style ID:

bright_plain_comic_v1

The following active files must use this style ID:

- docs/visual-style-lock.md
- docs/character-design-spec.md
- docs/character-brief.md
- docs/content-bible.md
- config/channel-config.json
- future image-generation prompts
- future Supabase asset records
- future JSON2Video templates

Luma's final phase 1 bathroom-outfit identifier is:

soft_pink_chest_towel

Deprecated identifier:

pink_or_cream_chest_towel

Reason:

The earlier identifier allowed unnecessary variation between pink and cream towels.

The final identifier establishes one consistent canonical design:

- soft pink towel
- secure chest-down coverage
- non-explicit presentation
- stable color and shape across all assets

Affected active files:

- docs/character-design-spec.md
- docs/character-brief.md
- docs/content-bible.md
- config/channel-config.json
- future character prompts
- future asset metadata

All production scene images must contain:

- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no logos
- no watermarks
- no generated text

---

## Decision 031 – Plain Chubby Character Reboot

Implementation phase:

WP05

Previous active style ID:

bright_plain_comic_v1

Previous active character concept:

- Moki as an orange cat
- Luma as an ivory cat
- more detailed polished comic rendering
- larger expressive eyes
- more developed shading
- more developed backgrounds
- more mature-looking character presentation

New binding style ID:

plain_chubby_comic_v2

New active character concept:

- Moki is a chubby orange cat
- Luma is a chubby snow-white fox
- both characters use very plain and minimal visual construction
- both characters use rounder and chubbier body shapes
- both characters use small black eyes
- both characters use simplified facial features
- both characters use thick clean outlines
- both characters use minimal shading
- both characters use very simple background treatment
- both characters must remain cute, iconic, and easy to reproduce

New active visual direction:

- ultra plain cute comic style
- minimal character detail
- highly simplified anatomy
- chubby body proportions
- thick readable outlines
- flat or near-flat color treatment
- only very light shading where necessary
- simple and highly repeatable shapes
- very simple scene construction
- strong recognizability
- strong suitability for scalable asset generation

Reason for the change:

The previous visual direction was still too detailed for the intended content system.

The new direction is preferred because it provides:

- lower generation complexity
- higher visual consistency
- easier reproducibility
- simpler prompt control
- better suitability for scalable asset libraries
- stronger icon-like recognition
- more platform-friendly cuteness
- a style closer to the desired plain relationship-comic direction

Species change:

Luma is no longer an anthropomorphic cat.

Luma is now defined as:

- a chubby snow-white anthropomorphic fox

This species change is binding for all future documents, prompts, reference sheets, assets, and videos.

Character-role summary after reboot:

Moki:

- orange cat
- blue hoodie
- dark trousers
- chubby proportions
- simple face
- small black eyes

Luma:

- snow-white fox
- pink hoodie
- dark trousers
- chubby proportions
- simple face
- small black eyes

Deprecated active references:

The following previously approved references are no longer active canonical references:

- ref_moki_standard_v1
- ref_luma_standard_v1

Their designs are superseded and must not be used as active visual anchors for future generation.

Their historical records may remain in the repository for traceability, but their canonical status must be changed in the reference register.

Affected active files:

- docs/visual-style-lock.md
- docs/character-design-spec.md
- docs/character-brief.md
- docs/content-bible.md
- docs/decision-log.md
- docs/canonical-reference-register.md
- config/channel-config.json
- prompts/moki-canonical-reference.md
- prompts/luma-canonical-reference.md
- prompts/couple-scale-reference.md

Affected future outputs:

- all new reference sheets
- all future story scenes
- all future production assets
- all future video templates
- all future asset metadata
- all future automation prompts

Production-image rule remains active:

All production scene images must contain:

- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no logos
- no watermarks
- no generated text

Speech bubbles and dialogue are still added later during video rendering.

Migration rule:

Before any new canonical reference is generated, all active documentation and prompt files must be synchronized to:

- Style ID: plain_chubby_comic_v2
- Moki as orange cat
- Luma as snow-white fox
- plain chubby comic design system

The next active canonical references must be created as:

- moki_standard_reference_v2
- luma_standard_reference_v2

The couple-scale reference must only be generated after both new individual reference sheets are approved.

Dialogue and speech bubbles are added later during video rendering.

---

## Decision 032 – Full-Body Canonical Turnaround Layout

Implementation phase:

WP05

Decision status:

approved

Previous individual reference-sheet layout:

1. front portrait
2. three-quarter portrait
3. side profile
4. full-body front view

New binding individual reference-sheet layout:

1. full-body front view
2. full-body three-quarter view
3. full-body side view
4. full-body back view

Reason for the change:

The user-approved Moki and Luma v2 designs use a consistent four-view full-body turnaround system.

This layout is preferred because it provides better control over:

- complete body proportions
- leg continuity
- arm continuity
- clothing continuity
- tail placement
- side-view silhouette
- back-view silhouette
- species distinction
- future scene consistency
- prevention of missing limbs or incomplete bodies

Binding layout rule:

Every individual canonical character reference sheet must contain exactly four complete full-body views:

- front
- three-quarter
- side
- back

Every view must show the complete character from the top of the ears to the bottom of both feet.

Required anatomy visibility:

- complete head
- complete torso
- both arms
- both legs
- both feet
- exactly one tail
- complete standard outfit

The character must not be cropped at:

- the waist
- the knees
- the ankles
- the feet
- the ears
- the tail

No bust or portrait-only views are required for the primary v2 canonical turnaround.

Separate portrait or expression sheets may be created later as optional references.

Binding visual order:

- front view in the upper-left position
- three-quarter view in the upper-right position
- side view in the lower-left position
- back view in the lower-right position

Binding content rule:

The reference image must contain:

- no character names
- no view labels
- no text
- no arrows
- no dimensions
- no speech bubbles
- no logos
- no watermarks
- no decorative environment

Affected references:

- ref_moki_standard_v2
- ref_luma_standard_v2

Affected files:

- docs/character-design-spec.md
- docs/canonical-reference-register.md
- prompts/moki-canonical-reference.md
- prompts/luma-canonical-reference.md
- docs/wp05-consistency-audit.md

Approved Moki v2 reference layout:

- full-body front
- full-body three-quarter
- full-body side
- full-body back

Approved Luma v2 reference layout:

- full-body front
- full-body three-quarter
- full-body side
- full-body back

The couple-scale reference remains unchanged and continues to use three visual groups:

1. standing front scale comparison
2. affectionate three-quarter couple two-shot
3. seated side-by-side scale comparison
