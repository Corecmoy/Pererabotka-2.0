from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "scripts" / "game.gd"
s = p.read_text(encoding="utf-8")
old = """func _apply_graphics(index: int) -> void:
	graphics_quality = clampi(index, 0, 2)
	if environment != null and environment.environment != null:
		environment.environment.fog_enabled = graphics_quality >= 1
		environment.environment.ambient_light_energy = [0.28, 0.22, 0.25][graphics_quality]
	for light in flicker_lights:
		if is_instance_valid(light):
			light.light_energy = [0.30, 0.38, 0.46][graphics_quality]
	_save_game_settings()
"""
new = """func _apply_graphics(index: int) -> void:
	graphics_quality = clampi(index, 0, 2)
	if environment != null and environment.environment != null:
		environment.environment.fog_enabled = graphics_quality >= 1
		environment.environment.ambient_light_energy = [0.28, 0.22, 0.25][graphics_quality]
	if sun_light != null:
		# Dynamic shadows are reserved for the highest preset on mobile.
		sun_light.shadow_enabled = graphics_quality >= 2
	for light in flicker_lights:
		if is_instance_valid(light):
			light.light_energy = [0.30, 0.38, 0.46][graphics_quality]
	_save_game_settings()
"""
if old not in s:
    raise SystemExit("Graphics settings function changed; refusing unsafe edit.")
s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("Added mobile-aware shadow quality scaling: off on low/medium, enabled on high.")
