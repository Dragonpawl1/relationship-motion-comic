# Decision Log – Moki & Luma

Status: configured
Version: 2.2
Last structural update: WP02

## Purpose

This document records the binding decisions for phase 1 of the Moki & Luma relationship-motion-comic project.

All future prompts, database structures, assets, templates, and workflows must remain consistent with these decisions.

A decision may only be changed through a documented new decision entry.

---

## Decision 001 – Project Strategy

The project will begin with a cheap and fully functional phase 1.

Phase 1 priorities:

1. low implementation effort
2. low operating cost
3. reliable automated production
4. sufficient visual quality
5. validation of the content format
6. later scalability

Advanced functionality will only be introduced after the phase 1 format has been validated.

---

## Decision 002 – Working Channel Identity

The working channel and couple name is:

Moki & Luma

The name is used internally throughout the project.

Before public launch, the following must be checked:

- social-media handle availability
- trademark conflicts
- similar existing character brands
- domain availability
- risk of confusion with existing couple-character formats

Until this review is complete, Moki & Luma is treated as a working brand name.

---

## Decision 003 – Character IDs

Moki:

- display name: Moki
- internal ID: cat_moki_01

Luma:

- display name: Luma
- internal ID: cat_luma_01

The previous generic IDs must not be used:

- cat_male_01
- cat_female_01

All future technical structures must use:

- cat_moki_01
- cat_luma_01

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

- warm orange or caramel fur
- slightly broader body proportions
- large expressive eyes
- caring and playfully confused personality

Luma:

- soft cream or ivory fur
- slightly smaller body proportions
- large expressive eyes
- expressive, cheeky, and slightly dramatic personality

Character design must remain consistent across all assets.

---

## Decision 006 – Outfit System

Moki has three phase 1 outfit categories:

- standard: blue hoodie and neutral trousers
- sleepwear: dark blue pajama shirt
- bathroom: blue waist towel

Luma has three phase 1 outfit categories:

- standard: pink hoodie and neutral trousers
- sleepwear: soft pink pajama shirt
- bathroom: pink or cream chest towel

Each outfit category must remain visually consistent.

Outfit changes outside these defined categories are not allowed in phase 1.

---

## Decision 007 – Language

The primary content language is English.

Dialogue must use:

- simple international English
- short sentences
- mobile-readable wording
- minimal regional slang
- no unnecessarily complex vocabulary

Captions and hashtags will also be produced in English.

---

## Decision 008 – Target Market

The target market is international.

The primary audience is:

- age 18 to 34
- viewers interested in relationship humor
- viewers who recognize familiar couple situations
- viewers likely to share relatable relationship content

The desired audience reaction is:

"That is exactly us."

---

## Decision 009 – Publishing Platforms

Phase 1 publishing targets are:

- TikTok
- Instagram Reels
- YouTube Shorts

Automatic public publishing remains disabled during development.

Development videos must initially be:

- private
- unlisted
- or manually reviewed before publication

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

Flowise and Langflow are not part of phase 1.

A custom FFmpeg or Remotion renderer is not part of phase 1.

---

## Decision 011 – Video Format

Each video must use:

- vertical 9:16 format
- 1080 × 1920 resolution
- 22 to 32 seconds total duration
- 3 to 5 scenes
- 4 scenes as the default
- speech bubbles
- no voice-over in phase 1
- one licensed background-music loop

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

Equivalent percentage target:

- sweet_everyday: 40%
- cheeky_romantic: 30%
- light_misunderstanding: 30%

The distribution is a target across multiple videos.

It does not need to be exact on every individual day.

---

## Decision 013 – Sweet Everyday Content

Sweet everyday stories focus on recognizable relationship behavior.

Examples include:

- stealing food
- stealing the blanket
- stealing a hoodie
- cuddling
- falling asleep quickly
- choosing music in the car
- fighting over room temperature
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

Allowed examples include:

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

Cheeky content must always remain:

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

Allowed examples include:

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

Every story must end in an emotionally positive state.

Required final emotional states:

- affectionate
- playful
- safe
- connected

Allowed endings include:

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

Breakups and unresolved conflicts are not allowed.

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

## Decision 018 – Visual Style

The visual style is:

- original stylized 3D editorial comic
- cute
- soft and rounded
- expressive
- non-photorealistic
- suitable for repeatable short-form content
- designed with clear speech-bubble space

The characters and scenes must remain original.

Existing branded couple characters must not be copied or closely reproduced.

The project may use the general category of cute couple-animal content as inspiration, but not the protected design identity of an existing character pair.

---

## Decision 019 – Phase 1 Locations

The allowed phase 1 locations are:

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

Optional prepared environmental movement may include:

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
- complex hand or paw movement
- detailed undressing animation
- detailed shower animation
- complex clothing simulation
- complex fur simulation
- multi-character choreography

The renderer must not be expected to invent missing character motion.

---

## Decision 022 – Motion Fallback

If a prepared motion asset does not exist, the system must use one of these fallbacks:

1. static
2. slow_zoom_in
3. slow_zoom_out

A missing animation must never stop the entire production pipeline if a static asset is available.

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
- no music louder than the dialogue-reading experience allows

Optional sound effects may be introduced later.

---

## Decision 026 – Development Publishing Safety

Automatic public publishing is disabled during development.

The system must not publicly publish test videos until:

- the story output has been validated
- the asset selection has been validated
- speech bubbles are readable
- the video has been reviewed
- the publishing integration has been tested privately or as unlisted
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

Future changes must not silently overwrite existing decisions.

Every material change must include:

- a new decision number
- the date or implementation phase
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

The project used the visual direction:

- original stylized 3D editorial comic
- soft matte 3D rendering
- simplified 3D materials
- animated-film-inspired depth
- moderate environmental detail

New state:

The selected and binding phase 1 visual direction is:

bright_plain_comic_v1

The selected style uses:

- bright plain digital comic illustration
- polished cartoon rendering
- clean and readable outlines
- vivid saturated colors
- soft cel shading
- large expressive eyes
- warm and simple backgrounds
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

The previous 3D editorial direction created unnecessary visual complexity and was less aligned with the preferred channel identity.

Affected files:

- docs/visual-style-lock.md
- docs/character-design-spec.md
- docs/content-bible.md
- docs/style-variant-brief.md
- config/channel-config.json
- future image-generation prompts
- future Supabase asset metadata
- future JSON2Video templates

Affected tools and workflows:

- image generation
- OpenAI prompt generation
- Supabase asset management
- JSON2Video rendering
- Make automation

Migration rule:

All new canonical character references and production assets must use:

bright_plain_comic_v1

The following previous visual-style identifiers are deprecated:

- original_stylized_3d_editorial_comic
- soft_editorial_3d
- clean_graphic_3d
- warm_cinematic_3d
- soft_storybook_3d

Deprecated identifiers may remain in historical documentation for traceability, but they must not be used for new asset generation.

Production-image rule:

Base scene images must contain:

- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no logos
- no watermarks

Speech bubbles and written dialogue will be added during video rendering.

Reference status:

The approved comic examples define the intended visual direction.

They are not yet frozen canonical character references.

The character design becomes frozen only after approval of:

- canonical Moki reference sheet
- canonical Luma reference sheet
- couple scale reference
- outfit references
- expression references
- approved recurring couple poses
