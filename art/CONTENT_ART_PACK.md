# PERERABOTKA — content art pack

This branch contains original additions for the HOPPER facility and mascot cast. The content patches are wired into the Godot Android CI workflow on this branch.

## Included content

- `patches/pererabotka_character_art_pass.py`: generates six seamless 256×256 character surface maps and adds costume seams, rivets, Ping dials and Madam Saldo feather details. Hopper remains a human character wearing the rabbit suit.
- `patches/pererabotka_hide_lockers.py`: replaces the six east-wing locker props with interactable hide spots, adds a mobile-friendly exit overlay and makes nearby mascots search a locker before catching the player.
- `patches/pererabotka_wall_art_gallery.py` and `art/posters/`: five distinct framed original HOPPER recruitment, safety, park, shift-roster and employee-of-the-month posters.
- `patches/pererabotka_facility_dressing.py`: reception CRT/phone/keyboard, office desk details, mugs, paper, wall clock, noticeboard, workshop tool wall, emergency cabinet, plants and waste bins.
- `patches/pererabotka_park_dressing.py`: separate park perimeter, entrance sign, animated swing, second bench, path lights, litter and abandoned toy. Park surfaces use existing PBR maps.
- `patches/pererabotka_soundscape_expansion.py`: generated park wind/bird ambience and enclosed-locker low hum/heartbeat loops, connected to the intro and hiding transitions.

## Application order

The Android workflow applies the pack after the existing environment, mascot-model, mascot-animation and architecture patches:

1. Character art pass after mascot model and animation generation.
2. Facility dressing after the room-furniture and east/west-wing geometry exists.
3. Functional lockers after the east-wing locker row exists.
4. Wall-art gallery after the expanded wings and poster SVG files are present.
5. Park dressing after the separate cinematic park and its camera set are created.
6. Soundscape expansion after the locker methods and intro/night transitions exist.

## Validation

The workflow checks patch execution and generated content assets, then runs the project validator, Godot resource import/script validation, a headless startup smoke test and Android APK export. A successful source patch run alone does not mean the final game has passed runtime validation; see the latest GitHub Actions run and artifact status.
