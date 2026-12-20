from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "scripts" / "game.gd"
s = p.read_text(encoding="utf-8")
if "var park_sun_light: DirectionalLight3D" not in s:
    anchor = "var sun_light: DirectionalLight3D\n"
    if anchor not in s:
        raise SystemExit("Main sun declaration not found.")
    s = s.replace(anchor, anchor + "var park_sun_light: DirectionalLight3D\n", 1)

old = """	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-24, -32, 0)
	sun.light_color = Color("b9a78d")
	sun.light_energy = 0.55
	sun.shadow_enabled = true
	park_root.add_child(sun)
"""
new = """	park_sun_light = DirectionalLight3D.new()
	park_sun_light.rotation_degrees = Vector3(-24, -32, 0)
	park_sun_light.light_color = Color("b9a78d")
	park_sun_light.light_energy = 0.55
	park_sun_light.shadow_enabled = graphics_quality >= 2
	park_root.add_child(park_sun_light)
"""
if old not in s:
    raise SystemExit("Park sun creation block not found.")
s = s.replace(old, new, 1)
old2 = """	if sun_light != null:
		# Dynamic shadows are reserved for the highest preset on mobile.
		sun_light.shadow_enabled = graphics_quality >= 2
"""
new2 = """	if sun_light != null:
		# Dynamic shadows are reserved for the highest preset on mobile.
		sun_light.shadow_enabled = graphics_quality >= 2
	if park_sun_light != null:
		park_sun_light.shadow_enabled = graphics_quality >= 2
"""
if old2 not in s:
    raise SystemExit("Graphics shadow quality block not found.")
s = s.replace(old2, new2, 1)
p.write_text(s, encoding="utf-8")
print("Park and gameplay directional shadows now follow the selected mobile graphics preset.")
