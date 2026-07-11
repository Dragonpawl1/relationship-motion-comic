# Motion Rules – Moki & Luma

Status: configured
Version: 1.0

## 1. Purpose

This document defines the allowed motion complexity for phase 1 of the automated Moki & Luma video-production system.

The production system is based primarily on reusable static scene assets.

Motion exists to add visual life and maintain attention without requiring complex character animation.

The main priorities are:

1. reliable rendering
2. low implementation effort
3. readable dialogue
4. visual consistency
5. reusable assets
6. low production cost

## 2. Phase 1 Production Principle

Most scenes use one static background image containing Moki, Luma, or both characters.

The renderer may add:

- camera zoom
- camera pan
- light scene shake
- simple transition
- speech bubbles
- optional environmental overlay
- optional short frame sequence

Phase 1 does not use character rigging, skeletal animation, complex 3D animation, or detailed lip synchronization.

## 3. Motion Complexity Levels

### Level 1 – Standard Motion

Level 1 motion must be supported by every phase 1 scene.

Allowed:

- static
- slow_zoom_in
- slow_zoom_out
- slow_pan_left
- slow_pan_right
- slow_pan_up
- slow_pan_down
- short_reaction_shake

Level 1 motion is applied to the complete scene image.

No separate character layers are required.

### Level 2 – Optional Environmental Motion

Level 2 motion may be used only when a prepared overlay or background loop exists.

Allowed:

- bathroom_steam
- kitchen_steam
- moving_car_background
- subtle_car_bounce
- curtain_movement
- light_screen_glow
- subtle_light_change
- small_blanket_overlay

Level 2 motion must not require the renderer to invent new movement.

The required loop, overlay, or secondary asset must already exist in the asset library.

### Level 3 – Optional Frame Sequence

Level 3 motion may use two or three prepared images shown in sequence.

Allowed examples:

- short_kiss_sequence
- short_hug_sequence
- surprised_reaction_sequence
- embarrassed_reaction_sequence
- playful_lean_sequence
- blanket_pull_sequence

A frame sequence must remain short and simple.

It must not require smooth cinematic character animation.

## 4. Default Motion Rule

Every scene should normally use:

- one Level 1 motion
- optionally one Level 2 motion

A Level 3 frame sequence replaces normal character motion for that scene.

Do not use multiple strong movements in the same scene.

Recommended combinations:

- slow_zoom_in
- slow_zoom_in plus bathroom_steam
- slow_pan_right plus moving_car_background
- static plus subtle_car_bounce
- short_reaction_shake
- short_kiss_sequence plus slow_zoom_in
- short_hug_sequence plus slow_zoom_out

## 5. Camera Movement Rules

Camera movement must be:

- slow
- smooth
- predictable
- easy to render
- compatible with speech-bubble readability

Camera movement must not:

- move faces outside the visible frame
- move speech bubbles outside the safe area
- cause important objects to disappear
- create fast or uncomfortable movement
- reveal empty areas outside the scene image
- reduce dialogue readability

## 6. Character Movement Representation

Character movement is not generated from a single flattened image.

Character movement may only be represented through:

- complete scene movement
- a prepared transparent overlay
- a prepared short loop
- a prepared two-frame sequence
- a prepared three-frame sequence
- a cut between two compatible scene assets

Examples:

### Kiss

Use:

- image 1: characters close together
- image 2: characters kissing
- optional image 3: affectionate reaction

Do not create detailed animated mouth movement.

### Hug

Use:

- image 1: characters facing each other
- image 2: characters hugging
- optional slow zoom

Do not create complex arm animation.

### Embarrassed Reaction

Use:

- reaction image
- optional short scene shake
- optional blush overlay

### Dream-Related Anger

Use:

- Luma mock-angry reaction image
- Moki confused reaction image
- simple cut or crossfade

## 7. Environmental Motion Rules

### Bathroom

Allowed:

- static bathroom scene
- slow zoom
- prepared steam overlay
- light condensation effect

Not allowed:

- detailed shower animation
- visible nudity
- detailed undressing
- complex water simulation

### Car

Allowed:

- static interior scene
- prepared moving exterior background
- subtle vertical movement
- slight scene bounce
- slow zoom

Not allowed:

- complex driving animation
- changing camera perspectives during one scene
- detailed steering animation
- dangerous driving behavior

### Kitchen

Allowed:

- static cooking scene
- prepared steam overlay
- light screen or appliance glow
- slow pan

Not allowed:

- complex cooking animation
- detailed hand movement
- multiple moving objects

### Bedroom

Allowed:

- static bed scene
- slow zoom
- small blanket overlay
- short hug or kiss sequence
- light reaction shake

Not allowed:

- detailed undressing
- explicit movement
- complex blanket physics
- detailed body animation

### Living Room

Allowed:

- static sofa scene
- slow pan
- slow zoom
- short cuddle sequence
- television glow overlay

Not allowed:

- complex walking animation
- detailed object interaction
- multiple moving background elements

## 8. Allowed Transitions

Phase 1 transition IDs:

- hard_cut
- short_fade
- short_crossfade
- quick_zoom_transition

Default transition:

- hard_cut

Recommended transition duration:

- 0.15 to 0.50 seconds

Transitions must remain short.

They must not reduce the available reading time.

## 9. Forbidden Phase 1 Motion

Do not use:

- walking_cycles
- running
- dancing
- jumping
- detailed_hand_animation
- detailed_paw_animation
- complex_body_animation
- detailed_lip_sync
- character_rigging
- skeletal_animation
- complex_3d_animation
- cinematic_tracking_shots
- rotating_camera
- complex_camera_orbits
- complex_clothing_animation
- complex_hair_or_fur_animation
- detailed_shower_animation
- detailed_undressing_animation
- multi_character_choreography
- multiple_independent_character_movements
- advanced_particle_simulation

## 10. Scene Duration Rules

Recommended duration per scene:

- three-scene story: 7 to 10 seconds per scene
- four-scene story: 5 to 8 seconds per scene
- five-scene story: 4 to 7 seconds per scene

The total video duration must remain between:

- minimum: 22 seconds
- maximum: 32 seconds

The duration of each scene must provide enough time to read the complete dialogue.

## 11. Dialogue and Motion Priority

Speech-bubble readability has priority over animation.

During motion:

- text must remain sharp
- text must remain fully visible
- text must not move rapidly
- text must not overlap character faces
- text must not leave the safe area
- text must remain visible long enough to read

Speech bubbles should normally remain fixed while the background image moves subtly.

## 12. Safe-Area Rules

The production format is:

- width: 1080 pixels
- height: 1920 pixels
- aspect ratio: 9:16

Important character faces and speech bubbles should remain away from:

- the upper interface area
- the lower caption area
- the right-side platform controls
- the extreme outer edges

The final template will define exact safe-area measurements.

Until then, important content should remain within the central visual area.

## 13. Asset Motion Capability

Every visual asset must later receive one motion capability value.

Allowed values:

- static_only
- camera_motion
- environmental_overlay
- frame_sequence

### static_only

The asset may only be shown without movement or with a simple transition.

### camera_motion

The asset supports zoom or pan movement.

### environmental_overlay

The asset supports an additional prepared overlay such as steam or screen glow.

### frame_sequence

The asset belongs to a prepared two-frame or three-frame sequence.

## 14. Asset Sequence Rules

Assets belonging to a sequence must share:

- identical characters
- identical outfits
- identical location
- identical camera perspective
- compatible lighting
- compatible framing
- consistent background design

Sequence assets must use a shared sequence ID.

Example:

- sequence ID: moki_luma_bedroom_kiss_01
- frame 1: approach
- frame 2: kiss
- frame 3: affectionate reaction

## 15. Rendering Rule

The renderer must never be expected to create missing character animation.

Make, JSON2Video, or any future renderer may only use:

- existing image assets
- existing overlays
- existing frame sequences
- predefined camera movement
- predefined transitions
- predefined speech-bubble layouts

If a required motion asset does not exist, the system must fall back to:

- static
- slow_zoom_in
- or slow_zoom_out

## 16. Phase 1 Success Standard

A phase 1 video is considered visually successful when:

- every scene is understandable
- Moki and Luma remain consistent
- dialogue remains readable
- movement feels subtle and intentional
- no complex animation is required
- no scene requires manual video editing
- the full video can be rendered automatically
