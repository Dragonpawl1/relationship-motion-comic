# Motion Rules v3 – Character Action First

Status: binding for all newly generated videos
Version: 3.0
Effective: 2026-08-14

This standard supersedes `docs/motion-rules-v2.md` wherever the two conflict. The v2 Foley quality rules remain in force.

## Core principle

Motion must come from Moki, Luma, or a physically moving story object — not from the camera.

A video is not considered animated merely because the frame zooms, pans, shakes, drifts, or slowly scales. Camera movement is not a substitute for character animation.

Future Moki & Luma videos use clear, plakative, readable actions. The animation may be deliberately simple and does not need photorealistic biomechanics or uninterrupted motion. Short holds between actions are allowed. What matters is that the characters visibly perform real actions.

## Major action requirement

Every scene with an on-screen character must contain at least two clearly readable character-action beats unless the scene is an intentionally short reaction beat under four seconds.

For a normal four-scene story, at least three scenes must contain visible arm, hand/paw, leg, or whole-body displacement.

Examples that count as major character action:
- walking or taking visible steps
- running or hurrying into frame
- sitting down or standing up
- turning the torso or whole body away/toward someone
- waving
- crossing or opening the arms
- reaching for or taking another character's hands/paws
- stepping toward or away from another character
- stamping or tapping a foot when the leg movement is clearly visible
- picking up, putting down, opening, closing, pulling, pushing, or handing over a prop
- hugging with approach and arm closure
- kissing with visible lean/approach and contact
- cuddling with a visible body-position change
- pulling a blanket or moving an object with the arms/hands

## Micro-motion does not satisfy the requirement

The following may be used as secondary detail, but never count as the scene's required major actions:
- idle breathing
- blinking
- eye movement
- gaze shift
- eye roll
- tiny head bob
- subtle ear movement
- subtle tail movement
- tiny weight shift
- ambient floating particles

A scene containing only these movements fails v3 motion QA.

## Camera policy

Default camera mode is `static`.

For newly generated production scenes:
- no slow zoom as primary motion
- no slow pan as primary motion
- no push-in as primary motion
- no camera shake as primary motion
- no Ken Burns effect as primary motion
- no artificial frame drift used to make a still image appear animated

A cut, crossfade, or fade between scenes is allowed. A deliberately motivated camera move may be approved later, but it never earns character-motion credit.

## Action sequencing

Every scene motion brief should identify, in order:
1. start pose/position
2. major action beat 1
3. major action beat 2
4. optional additional major actions
5. end pose/position

The character may hold a pose briefly between actions. Continuous movement is not required.

The end pose should connect plausibly to the next scene. Preserve direction of travel, screen side, props, outfit, scale, lighting, and character identity.

## Interaction standards

### Walking
Show actual leg alternation or clearly readable stepping. Body translation across the floor is required. Moving the background while the character remains frozen does not count as walking.

### Hug
Show approach/open arms, arm closure/contact, and a held or settled embrace. A static contact image plus camera zoom does not count.

### Kiss
Show lean/approach, visible contact, and release or settled follow-through. If two kisses are shown, they must be two distinct contact beats separated by a small release or pause.

### Sit / stand
The torso and hips must visibly change height/position and the legs must participate in the action. A cut from standing to seated may be used only when the story intentionally skips the action; when `sit_down` is specified, the action itself must be visible.

### Door interaction
Show the arm/hand/paw interaction when a character operates the door where practical, plus visible door travel. Door movement may also be an environmental action when the character enters through it.

## Story-generation requirement

The story generator remains schema-compatible with `schemas/story.schema.json`. Because that legacy story schema does not contain a dedicated action array, the ordered major-action sequence must be written explicitly into each scene's `image_brief.action` field.

Downstream motion planning converts that text into `schemas/character-action-plan-v3.schema.json`.

## Foley

All v2 Foley rules remain binding. Use `config/sfx-library.json`. Unapproved Foley remains prohibited. Blinks, eye rolls, gaze shifts, and most head turns remain silent.

## Acceptance gate

A new video passes v3 motion QA only when:
- the camera is static by default and is not the apparent source of motion;
- each normal on-screen scene contains at least two major character actions;
- a majority of scenes contain visible limb or whole-body displacement;
- micro-motion is secondary only;
- walking, hugging, kissing, sitting, standing, reaching, and similar named actions are visibly performed rather than implied by cuts or camera effects;
- the action sequence is readable even with the audio muted;
- canonical Moki/Luma appearance is preserved;
- Foley, when used, satisfies the existing three-pass approval gate.
