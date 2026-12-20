# 2D pixel-art rebuild required

## Why the current APK workflow is not valid

The current Android workflow applies a 3D first-person implementation to the project. Its patch chain creates or expects `Node3D`, `MeshInstance3D`, `Camera3D`, `StandardMaterial3D`, 3D meshes, procedural PBR maps, and first-person 3D hands. This conflicts with the required 2D pixel-art game.

## Safety change

The repair branch adds a preflight check before any gameplay patches or APK export. If 3D gameplay/rendering classes are found in the core GDScript files, the workflow stops rather than publishing another APK that is technically built but is the wrong game.

## Required implementation before enabling APK export

- Replace the 3D player/camera/world with a 2D scene using `Node2D`, `CharacterBody2D`, `Camera2D`, sprites, and 2D collision.
- Rebuild rooms and the 16-location navigation as 2D scenes; keep the outdoor park separate.
- Rebuild mascot visuals and animations as sprite sheets/AnimatedSprite2D, retaining the approved character identities and story.
- Implement office/tablet/camera UI, wristwatch-only time display, flashlight, fatigue and psychosis meters, designated hiding places, generator/fuel and door power in 2D.
- Remove or replace all 3D-only patch scripts; do not generate PBR maps or first-person 3D hands.
- Run Godot import, headless startup, gameplay smoke tests, then export and install-test the APK.

The original `main` branch and old NEXORA backup are untouched by this repair branch.
