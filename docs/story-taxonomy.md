# Story Taxonomy – Moki & Luma

Status: active
Version: 2.0
Project phase: phase_1
Language: English
Style ID: plain_chubby_comic_v2
Character system: Moki & Luma v2
Taxonomy status: approved for story-system implementation

## 1. Purpose

This document defines the binding story taxonomy for Moki & Luma.

It standardizes:

- primary story categories
- secondary story tags
- approved archetypes
- scene functions
- emotional structures
- conflict types
- resolution types
- recurring locations
- reusable props
- long-distance situations
- automated story metadata
- story rejection criteria

This taxonomy is used by:

- OpenAI story generation
- Make automation
- story validation
- asset selection
- production planning
- JSON2Video rendering
- caption generation
- publishing analytics

This document must be used together with:

- docs/content-bible.md
- docs/character-brief.md
- docs/character-design-spec.md
- docs/visual-style-lock.md
- docs/motion-rules.md
- config/channel-config.json

## 2. Core Story Principle

Every Moki & Luma story must focus on one small, recognizable relationship moment.

A valid Phase 1 story should normally contain:

1. one clear everyday situation
2. one simple emotional expectation
3. one light turn or misunderstanding
4. one affectionate or reassuring resolution

The story must remain:

- simple
- relatable
- emotionally safe
- visually producible
- internationally understandable
- suitable for 3 to 5 scenes
- suitable for approximately 22 to 32 seconds

## 3. Primary Categories

Every story must receive exactly one primary category.

Approved primary category IDs:

```text
sweet_everyday
cheeky_romantic
light_misunderstanding
```

The category distribution target is:

- `sweet_everyday`: 40 percent
- `cheeky_romantic`: 30 percent
- `light_misunderstanding`: 30 percent

These percentages are long-term publishing targets.

They are not strict daily quotas.

## 4. Category – Sweet Everyday

Primary category ID:

```text
sweet_everyday
```

Target share:

40 percent

Definition:

Small caring actions, shared routines, emotional support, waiting, comfort, missing each other, or quiet romantic connection.

Typical emotional pattern:

1. one character notices or anticipates something
2. a caring action becomes visible
3. the other character understands the meaning
4. the story ends with warmth or affection

Approved examples:

- waiting by the door
- bringing tea
- saving the last snack
- warming the bed
- sharing a blanket
- noticing a bad day
- waiting for a message
- falling asleep together
- preparing a small surprise
- looking at the same moon
- welcoming the other home
- offering the better seat
- remembering a small detail
- making room on the sofa

Preferred emotional tones:

- warm
- soft
- comforting
- affectionate
- reassuring
- lightly humorous

Avoid:

- excessive sadness
- sacrifice presented as suffering
- guilt-based romance
- emotional dependence presented as unhealthy
- serious loneliness without resolution

## 5. Category – Cheeky Romantic

Primary category ID:

```text
cheeky_romantic
```

Target share:

30 percent

Definition:

Playful romantic attraction, teasing, flirting, cuddling, stealing space or clothing, or creating humorous excuses for physical closeness.

Typical emotional pattern:

1. one character notices or creates a romantic opportunity
2. the other character reacts with surprise or playful resistance
3. a cheeky intention is revealed
4. the story ends with mutual affection

Approved examples:

- stealing the warm sofa spot
- wearing the other character's hoodie
- pretending not to want attention
- catching the other staring
- claiming the better side of the bed
- creating an excuse to cuddle
- teasing about a kiss
- playful blanket competition
- pretending not to miss the other
- sitting deliberately too close
- asking the other to move closer
- playful towel situations

Required limits:

- consensual
- non-explicit
- cute
- affectionate
- platform-appropriate
- clearly adult through context

Avoid:

- visible nudity
- sexualized framing
- coercion
- explicit sexual behavior
- fear-based flirting
- body-focused jokes
- age-ambiguous romantic situations

## 6. Category – Light Misunderstanding

Primary category ID:

```text
light_misunderstanding
```

Target share:

30 percent

Definition:

A simple incorrect assumption, missed hint, timing issue, forgotten detail, or harmless communication mistake that resolves positively.

Typical emotional pattern:

1. one character expects something
2. the other character acts differently
3. the reason or misunderstanding is revealed
4. the relationship is repaired through honesty, humor, or affection

Approved examples:

- arriving three minutes late
- misunderstanding a message
- forgetting a snack
- bringing the wrong item
- missing a romantic hint
- assuming the other is upset
- misunderstanding who owns the sofa spot
- both planning the same surprise
- misreading a short text message
- forgetting why one entered the room
- believing the other forgot an important detail

Required resolution:

- explanation
- apology
- affectionate gesture
- shared joke
- small surprise
- mutual realization

Avoid:

- serious deception
- betrayal
- infidelity
- prolonged silent treatment
- humiliation
- manipulation
- unresolved negative endings

## 7. Secondary Tags

A story may receive multiple secondary tags.

Secondary tags add context but do not replace the primary category.

Approved secondary tag IDs:

```text
cozy
domestic
romantic
playful
reunion
temporary_long_distance
waiting
sofa
bedtime
food
message
workday
travel
comfort
surprise
shared_routine
mild_jealousy
sleepy
seasonal
rainy_day
nighttime
phone_interaction
physical_affection
emotional_reassurance
```

Recommended number of secondary tags:

- minimum: 1
- preferred: 2 to 4
- maximum: 5

Do not create new secondary tags automatically without updating this taxonomy.

## 8. Long-Distance Classification

Temporary long-distance content is not a fourth primary category.

It is represented through the secondary tag:

```text
temporary_long_distance
```

Recommended share:

- approximately 5 to 10 percent of published stories

A long-distance story must still receive one primary category.

Common classification:

```yaml
primary_category: sweet_everyday
secondary_tags:
  - temporary_long_distance
  - nighttime
  - message
  - emotional_reassurance
```

Permitted causes:

- work trip
- family visit
- short holiday
- travel delay
- temporary project
- separate hotel rooms
- short period in different cities

Long-distance stories must communicate:

- trust
- affection
- emotional closeness
- missing each other
- anticipation of reunion
- shared routines despite distance

They must not communicate:

- abandonment
- permanent separation
- distrust
- infidelity
- relationship instability
- surveillance
- emotional pressure

## 9. Story Archetype Structure

Each reusable archetype must define:

- `archetype_id`
- primary category recommendation
- permitted secondary tags
- setup
- development
- turn
- resolution
- reusable locations
- reusable props
- emotional limits
- visual-production limits

A story may use:

- one approved archetype
- one approved archetype with a controlled variation
- one new archetype that passes all taxonomy rules

New recurring archetypes must later be added to this document.

## 10. Approved Archetype – Waiting by the Door

Archetype ID:

```text
waiting_by_the_door
```

Recommended primary categories:

```text
sweet_everyday
light_misunderstanding
```

Recommended secondary tags:

```text
waiting
reunion
domestic
workday
travel
physical_affection
```

Core concept:

One character expects the other at a specific time and waits near the entrance.

Default scene structure:

### Scene 1 – Setup

- one character checks the time
- the character waits beside the door
- anticipation is immediately visible

### Scene 2 – Development

- the other character arrives
- the arrival is slightly later than expected
- the waiting character reacts

### Scene 3 – Turn

- the delay becomes the playful conflict
- the arriving character reveals a reason, snack, gift, or surprise

### Scene 4 – Resolution

- the waiting character accepts the explanation
- the story ends with a hug, kiss, snack, or playful permission to enter

Approved role variations:

- Luma waits for Moki after work
- Moki waits for Luma after a trip
- one character falls asleep beside the door
- one character claims not to have been waiting
- the arriving character brings the other's favorite snack

Approved location IDs:

```text
apartment_entrance
front_door_interior
simple_hallway
hotel_room_entrance
```

Approved prop IDs:

```text
simple_clock
phone
keys
small_bag
snack_bag
small_gift
```

Example dialogue structure:

```text
Luma: “You said seven.”
Moki: “It is seven.”
Luma: “Seven-oh-three.”
Moki: “I brought snacks.”
Luma: “You may enter.”
```

Conflict level:

```text
very_light
```

Required ending tone:

```text
affectionate_reunion
```

## 11. Approved Archetype – Stealing the Warm Sofa Spot

Archetype ID:

```text
stealing_the_warm_sofa_spot
```

Recommended primary categories:

```text
cheeky_romantic
light_misunderstanding
```

Recommended secondary tags:

```text
sofa
cozy
domestic
playful
physical_affection
shared_routine
```

Core concept:

One character briefly leaves the sofa, and the other character takes the warm place.

Default scene structure:

### Scene 1 – Setup

- one character sits comfortably on the sofa
- the warm spot is visually established

### Scene 2 – Development

- the seated character leaves briefly
- the other character notices the empty place

### Scene 3 – Turn

- the second character occupies the warm spot
- the first character returns and objects

### Scene 4 – Resolution

- neither character fully moves
- they squeeze together or cuddle
- the stolen spot becomes an excuse for closeness

Approved role variations:

- Luma takes Moki's spot
- Moki takes Luma's spot
- one character claims the place was empty
- one character brings a blanket as negotiation
- one character deliberately leaves only enough room for cuddling

Approved location IDs:

```text
living_room_sofa
simple_couch
bedroom_seating_area
```

Approved prop IDs:

```text
blanket
pillow
mug
remote_control
snack_bowl
```

Example dialogue structure:

```text
Moki: “That was my spot.”
Luma: “It was empty.”
Moki: “For ten seconds.”
Luma: “And now it is warm.”
Moki: “Move over.”
Luma: “Closer.”
```

Conflict level:

```text
very_light
```

Required ending tone:

```text
cozy_affection
```

## 12. Approved Archetype – Shared Moon Long Distance

Archetype ID:

```text
shared_moon_long_distance
```

Recommended primary category:

```text
sweet_everyday
```

Required secondary tag:

```text
temporary_long_distance
```

Recommended additional secondary tags:

```text
nighttime
message
romantic
emotional_reassurance
travel
phone_interaction
```

Core concept:

Moki and Luma are temporarily in separate locations but look at the same moon.

Default scene structure:

### Scene 1 – Setup

- Moki stands or sits beside a simple nighttime window
- he looks toward the moon
- a quiet sense of distance is visible

### Scene 2 – Development

- Luma is shown in a separate but visually matching room
- she looks toward the same moon
- the composition mirrors or complements Moki's scene

### Scene 3 – Turn

- one character sends a short message
- the other reveals that they are already looking at the moon

### Scene 4 – Resolution

- both characters smile
- the same moon visually connects the locations
- the final line communicates closeness despite distance

Approved location IDs:

```text
moki_night_window
luma_night_window
simple_hotel_room
temporary_remote_room
moon_view
```

Approved prop IDs:

```text
phone
mug
pillow
simple_curtain
small_travel_bag
```

Example dialogue structure:

```text
Luma: “Are you looking too?”
Moki: “Always.”
```

Alternative dialogue structure:

```text
Luma: “Look at the moon.”
Moki: “I am.”
Luma: “It feels closer tonight.”
Moki: “Maybe because we share it.”
```

Conflict level:

```text
none_or_emotional_distance_only
```

Required ending tone:

```text
romantic_reassurance
```

Required production rule:

The same moon should visually connect both locations.

The rooms must remain simple and should not require identifiable cities, landmarks, or geographic detail.

## 13. Additional Approved Archetype IDs

The following archetypes are approved for future controlled use:

```text
saving_the_last_snack
stealing_the_blanket
wearing_the_other_hoodie
waiting_for_a_message
bringing_tea_without_asking
falling_asleep_during_a_movie
not_hungry_but_stealing_food
noticing_a_bad_day
preparing_a_small_surprise
working_while_the_other_wants_attention
remembering_a_small_detail
trying_to_take_a_serious_photo
warming_the_bed
independent_same_surprise
forgotten_reason_for_entering_room
claiming_the_better_bed_side
pretending_not_to_be_sleepy
```

These are approved concept IDs but are not yet fully specified archetypes.

Before full automation, the most frequently used archetypes should receive complete specifications similar to Sections 10 to 12.

## 14. Scene Function IDs

Each scene must receive exactly one primary scene function.

Approved scene function IDs:

```text
setup
development
turn
resolution
```

Optional additional function for five-scene stories:

```text
reaction
```

Typical four-scene sequence:

```text
scene_1: setup
scene_2: development
scene_3: turn
scene_4: resolution
```

Typical five-scene sequence:

```text
scene_1: setup
scene_2: development
scene_3: turn
scene_4: reaction
scene_5: resolution
```

Three-scene stories may use:

```text
scene_1: setup
scene_2: turn
scene_3: resolution
```

A story must not omit the resolution.

## 15. Scene Count Rules

Default scene count:

```text
4
```

Allowed range:

```text
3 to 5
```

Use three scenes when:

- the concept is extremely simple
- the setup and development can be combined
- dialogue remains clear
- the emotional turn is immediate

Use five scenes when:

- a reaction scene adds meaningful humor
- two separate locations must be established
- a reunion needs an additional visual beat
- the story remains within the target duration

Do not use five scenes merely to extend the video.

## 16. Conflict Level IDs

Approved conflict levels:

```text
none
very_light
light
```

### `none`

Used for:

- quiet affection
- shared routines
- gifts
- comfort
- moon scenes
- simple romantic moments

### `very_light`

Used for:

- stolen sofa spot
- stolen blanket
- playful waiting
- small timing complaint
- food sharing

### `light`

Used for:

- short misunderstanding
- missed hint
- wrong assumption
- forgotten small item
- incorrectly interpreted message

Do not generate:

```text
moderate
serious
severe
```

Phase 1 stories do not use serious relationship conflict.

## 17. Conflict Type IDs

Approved conflict type IDs:

```text
no_conflict
timing_mismatch
missed_hint
small_forgetting
wrong_assumption
shared_space_dispute
food_dispute
blanket_dispute
message_misinterpretation
attention_request
temporary_distance
playful_jealousy
same_plan_collision
```

A story should normally contain no more than one conflict type.

## 18. Resolution Type IDs

Every story must receive exactly one primary resolution type.

Approved resolution type IDs:

```text
hug
kiss
cuddle
shared_laughter
simple_apology
small_gift
food_sharing
making_room
honest_clarification
reassuring_message
quiet_shared_moment
romantic_reversal
mutual_realization
reunion
```

The final scene must visually or verbally communicate the selected resolution.

## 19. Ending Tone IDs

Every story must receive exactly one ending tone.

Approved ending tone IDs:

```text
warm
cozy
romantic
playful
reassuring
affectionate
cheeky_affectionate
quietly_emotional
affectionate_reunion
cozy_affection
romantic_reassurance
```

Forbidden ending tones:

```text
negative
threatening
humiliating
unresolved
hopeless
angry
fearful
```

## 20. Emotional State IDs

Approved emotional state IDs:

```text
neutral
happy
affectionate
calm
playful
cheeky
confused
surprised
sleepy
embarrassed
mildly_annoyed
apologetic
wistful
reassured
excited
anticipating
```

Each scene may assign one emotional state to each visible character.

Avoid using more than two strong emotional changes per character within one short story.

## 21. Location IDs

Approved reusable location IDs:

```text
apartment_entrance
front_door_interior
simple_hallway
hotel_room_entrance
living_room_sofa
simple_couch
bedroom_seating_area
bedroom
shared_bed
simple_kitchen
simple_bathroom
simple_car_interior
simple_cafe
park_bench
workplace_entrance
train_platform
simple_hotel_room
temporary_remote_room
moki_night_window
luma_night_window
moon_view
```

Location rules:

- use the smallest environment necessary
- avoid decorative clutter
- avoid identifiable brands
- avoid complex perspective
- avoid crowds
- avoid detailed city landmarks
- preserve reusable camera positions

A standard four-scene story should preferably use:

- one location, or
- a maximum of two simple locations

The `shared_moon_long_distance` archetype may use two matching rooms plus the shared moon visual.

## 22. Prop IDs

Approved reusable prop IDs:

```text
phone
simple_clock
keys
blanket
pillow
mug
snack_bag
snack_bowl
small_plate
small_gift
simple_bag
small_travel_bag
remote_control
book
umbrella
simple_suitcase
simple_curtain
```

Prop rules:

- use no more than three important props per scene
- props must have no readable labels
- props must remain unbranded
- props must support the story directly
- props must not require detailed hand interaction

## 23. Character Role Assignment

Both characters may perform either story role.

Approved role IDs:

```text
initiator
receiver
waiting_character
arriving_character
teasing_character
confused_character
comforting_character
comforted_character
message_sender
message_receiver
spot_owner
spot_thief
```

Avoid permanent role assignment.

Examples:

- Moki may wait in one story.
- Luma may wait in another story.
- Luma may steal the sofa spot.
- Moki may steal the sofa spot.
- Moki may send the first romantic message.
- Luma may send the first romantic message.

Character personalities should influence dialogue, but must not eliminate role variety.

## 24. Dialogue Function IDs

Each dialogue line should perform a clear function.

Approved dialogue function IDs:

```text
observation
question
answer
playful_accusation
clarification
emotional_reveal
cheeky_reply
apology
reassurance
romantic_punchline
final_affection
```

Dialogue should not exist only to explain the image.

Use visual storytelling whenever possible.

## 25. Dialogue Limits

Dialogue language:

```text
English
```

Preferred words per speech bubble:

```text
2 to 10 words
```

Maximum preferred words per bubble:

```text
12 words
```

Preferred bubbles per scene:

```text
0 to 2
```

A four-scene story should normally contain:

```text
4 to 7 total speech bubbles
```

Avoid:

- monologues
- exposition
- complex vocabulary
- regional slang
- cruelty disguised as sarcasm
- text-dependent visual jokes
- dialogue requiring cultural explanation

## 26. Story Duration

Target duration:

```text
22 to 32 seconds
```

Default target:

```text
approximately 26 seconds
```

Recommended scene-duration range:

```text
4 to 8 seconds per scene
```

The final timing will be controlled through the rendering configuration.

## 27. Visual Production Constraints

Every story must be producible using:

- static vertical images
- simple character poses
- reusable environments
- limited props
- small expression changes
- slow zoom
- slow pan
- simple fade
- simple crossfade
- minimal reaction effects

A valid Phase 1 story must not require:

- lip synchronization
- character rigging
- realistic walking
- complex hand animation
- vehicle animation
- crowd animation
- fight choreography
- complex perspective changes
- advanced visual effects

## 28. Outfit Rules

Until additional canonical outfits are approved, every standard story must use:

Moki:

```text
blue_hoodie_dark_trousers_v2
```

Luma:

```text
pink_hoodie_dark_trousers_v2
```

Do not generate stories requiring:

- pajamas
- towels
- formal clothing
- work uniforms
- costumes
- seasonal outfits
- dresses
- branded accessories

Such concepts remain pending until separate outfit references are approved.

## 29. Character Visual Continuity

Every story must preserve:

### Moki

- orange cat
- blue hoodie
- dark trousers
- chubby body
- small black eyes
- orange cat tail

### Luma

- snow-white fox
- pink hoodie
- dark trousers
- chubby body
- pointed fox ears
- large snow-white fox tail

### Shared

- Style ID: plain_chubby_comic_v2
- Moki scale: 1.00
- Luma scale: approximately 0.94
- minimal shading
- plain backgrounds
- thick clean outlines
- no human hands
- no additional limbs
- no additional tails

## 30. Production Image Text Rule

Production scene images must contain:

- no speech bubbles
- no dialogue
- no captions
- no panel numbers
- no character names
- no logos
- no watermarks
- no generated text

Dialogue and speech bubbles are added during rendering.

This rule applies to every archetype and every production asset.

## 31. Story Metadata Schema

Every generated story must later provide at least the following fields:

```json
{
  "story_id": "",
  "title_internal": "",
  "language": "en",
  "primary_category": "",
  "secondary_tags": [],
  "archetype_id": "",
  "conflict_level": "",
  "conflict_type": "",
  "resolution_type": "",
  "ending_tone": "",
  "scene_count": 4,
  "estimated_duration_seconds": 26,
  "character_roles": {
    "moki": "",
    "luma": ""
  },
  "location_ids": [],
  "prop_ids": [],
  "outfit_ids": {
    "moki": "blue_hoodie_dark_trousers_v2",
    "luma": "pink_hoodie_dark_trousers_v2"
  },
  "temporary_long_distance": false,
  "positive_ending": true,
  "requires_unapproved_asset": false,
  "scenes": []
}
```

This is a taxonomy-level schema preview.

The final technical JSON schema will be defined separately before Make automation is implemented.

## 32. Scene Metadata Preview

Each scene should later include fields similar to:

```json
{
  "scene_number": 1,
  "scene_function": "setup",
  "location_id": "",
  "visible_characters": [],
  "character_emotions": {
    "moki": "",
    "luma": ""
  },
  "character_actions": [],
  "prop_ids": [],
  "dialogue": [],
  "resolution_visible": false,
  "negative_space_position": "",
  "motion_type": ""
}
```

Do not treat this preview as the final rendering schema.

It exists to keep story taxonomy and future automation compatible.

## 33. Story Validation Rules

A story passes taxonomy validation only when:

- exactly one primary category is assigned
- category ID is approved
- scene count is between 3 and 5
- one clear archetype or concept is present
- one main conflict type or no conflict is assigned
- conflict level is approved
- one resolution type is assigned
- one ending tone is assigned
- the ending is positive
- dialogue is short
- required locations are simple
- required props are approved or easy to create
- approved outfits are sufficient
- no complex animation is required
- Moki and Luma remain emotionally safe
- the concept is internationally understandable

## 34. Immediate Story Rejection Criteria

Reject a story immediately when:

- it has no positive resolution
- it uses serious relationship conflict
- it includes abuse
- it includes coercion
- it includes infidelity
- it includes humiliation
- it includes explicit sexual content
- either character is portrayed as underage
- the conflict depends on fear
- the relationship appears unstable by default
- it requires more than five scenes
- it requires long dialogue
- it requires complex animation
- it requires an unapproved outfit
- it requires a large supporting cast
- it requires detailed worldbuilding
- it cannot be understood internationally
- it treats long-distance content as abandonment
- it presents manipulation as romantic

## 35. Immediate Visual Rejection Criteria

Reject a generated story asset when:

- Moki is not an orange cat
- Luma is not a snow-white fox
- Luma appears as a cat
- either character is thin
- either character becomes highly detailed
- clothing colors change
- Luma has a thin cat tail
- Moki has a fox tail
- human hands appear
- additional limbs appear
- additional tails appear
- a required tail is missing
- the background becomes highly detailed
- generated text appears
- speech bubbles appear inside production images

## 36. Phase 1 Taxonomy Priorities

Phase 1 prioritizes:

- reusable archetypes
- clear machine-readable IDs
- simple couple moments
- short dialogue
- positive endings
- limited locations
- limited props
- visual reproducibility
- emotional safety
- scalable story generation
- category distribution control

Phase 1 does not prioritize:

- serialized story arcs
- detailed backstories
- supporting characters
- fantasy settings
- action
- serious drama
- complex travel
- complex location continuity
- frequent costume changes

## 37. Binding Taxonomy Summary

Binding primary categories:

```text
sweet_everyday
cheeky_romantic
light_misunderstanding
```

Binding distribution:

```text
40 / 30 / 30
```

Binding long-distance tag:

```text
temporary_long_distance
```

Binding long-distance share:

```text
approximately 5 to 10 percent
```

Binding approved full archetypes:

```text
waiting_by_the_door
stealing_the_warm_sofa_spot
shared_moon_long_distance
```

Binding scene count:

```text
3 to 5
```

Binding default scene count:

```text
4
```

Binding ending requirement:

```text
positive and affectionate
```

Binding style ID:

```text
plain_chubby_comic_v2
```

Binding character IDs:

```text
cat_moki_01
fox_luma_01
```

## 38. Current Status

Primary categories:

approved

Secondary tags:

approved

Core archetypes:

approved

Long-distance classification:

approved

Story metadata preview:

approved for later schema development

Moki canonical reference v2:

not_generated

Luma canonical reference v2:

not_generated

Couple-scale reference v2:

not_generated

Character freeze:

not_active
