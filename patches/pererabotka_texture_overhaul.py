from pathlib import Path
import sys

root = Path(sys.argv[1])
art = root / "art" / "materials"
art.mkdir(parents=True, exist_ok=True)

# Lightweight, tileable original SVG material maps. They are intentionally subtle:
# detail comes from layered micro-patterns, not noisy high-contrast photo overlays.
patterns = {
    "plaster": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#aaa79d"/><g fill="none" stroke="#77766f" opacity=".22"><path d="M0 37 Q80 29 142 42 T280 38 T512 35 M0 166 Q100 154 188 171 T350 163 T512 169 M0 332 Q70 321 150 337 T330 330 T512 334" stroke-width="2"/><path d="M38 0 L31 110 M221 210 L214 300 M438 390 L430 512" stroke-width="1"/></g><g fill="#e1ddd1" opacity=".28"><circle cx="45" cy="82" r="2"/><circle cx="190" cy="122" r="1.5"/><circle cx="371" cy="64" r="2"/><circle cx="463" cy="281" r="1.5"/><circle cx="113" cy="420" r="2"/><circle cx="302" cy="472" r="1.5"/></g></svg>""",
    "concrete": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#777b78"/><g fill="#4d5351" opacity=".34"><circle cx="27" cy="41" r="3"/><circle cx="91" cy="116" r="2"/><circle cx="183" cy="52" r="2.5"/><circle cx="270" cy="145" r="3"/><circle cx="390" cy="70" r="2"/><circle cx="470" cy="188" r="3"/><circle cx="55" cy="295" r="2"/><circle cx="164" cy="390" r="3"/><circle cx="335" cy="322" r="2"/><circle cx="440" cy="450" r="2.5"/></g><g fill="none" stroke="#b6b8ae" opacity=".18"><path d="M0 128 Q120 120 210 133 T512 125 M0 358 Q150 347 290 365 T512 355" stroke-width="2"/><path d="M65 0 L60 70 M310 250 L304 305 M420 400 L415 512" stroke-width="1"/></g></svg>""",
    "steel": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#737b7b"/><g stroke="#c7ceca" opacity=".22"><path d="M0 24 H512 M0 30 H512 M0 178 H512 M0 184 H512 M0 330 H512 M0 336 H512" stroke-width="2"/><path d="M18 0 V512 M494 0 V512" stroke-width="3"/></g><g fill="#303a3b" opacity=".45"><circle cx="18" cy="18" r="5"/><circle cx="494" cy="18" r="5"/><circle cx="18" cy="494" r="5"/><circle cx="494" cy="494" r="5"/></g><g fill="#d0c8b3" opacity=".25"><rect x="36" y="72" width="440" height="2"/><rect x="36" y="438" width="440" height="2"/></g></svg>""",
    "paint": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#85847c"/><g fill="none" stroke="#454944" opacity=".28"><path d="M0 90 Q80 83 145 94 T280 89 T512 92 M0 270 Q90 261 180 274 T350 267 T512 271 M0 442 Q100 432 200 445 T380 439 T512 443" stroke-width="2"/><path d="M72 0 L66 56 M322 186 L317 234 M454 330 L449 390" stroke-width="1"/></g><g fill="#d6cdb8" opacity=".16"><circle cx="80" cy="180" r="2"/><circle cx="260" cy="35" r="2"/><circle cx="410" cy="220" r="2"/><circle cx="190" cy="390" r="2"/></g></svg>""",
    "fabric": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#77736a"/><g stroke="#c6bdab" opacity=".20" stroke-width="1"><path d="M0 0 L512 512 M-128 0 L384 512 M128 0 L640 512 M0 128 L384 512 M128 0 L512 384"/><path d="M512 0 L0 512 M640 0 L128 512 M384 0 L-128 512 M512 128 L128 512 M384 0 L0 384"/></g><g stroke="#292c2a" opacity=".16"><path d="M0 64 H512 M0 192 H512 M0 320 H512 M0 448 H512"/></g></svg>""",
    "wood": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#75604b"/><g fill="none" stroke="#342b23" opacity=".42"><path d="M0 58 Q90 28 180 60 T360 58 T512 54 M0 112 Q110 84 220 116 T420 108 T512 112 M0 240 Q100 211 205 243 T410 238 T512 241 M0 365 Q90 338 185 368 T380 360 T512 365 M0 455 Q110 430 230 460 T430 451 T512 456" stroke-width="3"/><path d="M55 0 Q80 80 50 160 T60 320 T55 512 M330 0 Q305 100 336 200 T325 400 T330 512" stroke-width="1"/></g></svg>""",
    "porcelain": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512"><rect width="512" height="512" fill="#d0cec4"/><g fill="none" stroke="#777d79" opacity=".15"><path d="M0 128 H512 M0 256 H512 M0 384 H512 M128 0 V512 M256 0 V512 M384 0 V512" stroke-width="2"/></g><g fill="#fff" opacity=".24"><path d="M18 18 H494 V494 H18 Z" fill="none" stroke="#fff" stroke-width="8"/></g></svg>""",
}
for name, svg in patterns.items():
    (art / f"{name}.svg").write_text(svg, encoding="utf-8")

game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")
old = """func _mat(color: Color, rough := 0.86, metallic := 0.0, emission := Color.BLACK) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metallic
	if emission != Color.BLACK:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = 1.4
	return m
"""
new = """func _mat(color: Color, rough := 0.86, metallic := 0.0, emission := Color.BLACK) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metallic
	# Original tileable PBR-style surfaces. The existing concrete/plaster/steel maps
	# remain on the main architecture; these add distinct finishes to props and annexes.
	if metallic >= 0.62:
		m.albedo_texture = load("res://art/materials/scratched_metal.svg")
		m.uv1_scale = Vector3(3.0, 3.0, 1.0)
	elif rough <= 0.28:
		m.albedo_texture = load("res://art/materials/stained_tile.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	elif rough >= 0.9 and color.r < 0.72 and color.g < 0.72:
		m.albedo_texture = load("res://art/materials/rust.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	elif rough >= 0.78:
		m.albedo_texture = load("res://art/materials/peeling_paint.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	else:
		m.albedo_texture = load("res://art/materials/grease.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	if emission != Color.BLACK:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = 1.4
	return m
"""
if old not in game:
    raise SystemExit("Game material factory did not match; no changes made.")
game = game.replace(old, new, 1)
game_path.write_text(game, encoding="utf-8")

mascot_path = root / "scripts" / "mascot.gd"
mascot = mascot_path.read_text(encoding="utf-8")
old_m = """func _mat(color: Color, rough := 0.82, metallic := 0.0, emission := Color.BLACK) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metallic
	if emission != Color.BLACK:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = 1.6
	return m
"""
new_m = """func _mat(color: Color, rough := 0.82, metallic := 0.0, emission := Color.BLACK) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	m.metallic = metallic
	# Soft fabric grain for mascot cloth; exposed metal gets a brushed finish.
	if metallic >= 0.45:
		m.albedo_texture = load("res://art/materials/steel.svg")
		m.uv1_scale = Vector3(2.5, 2.5, 1.0)
	elif rough >= 0.58:
		m.albedo_texture = load("res://art/materials/fabric.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	else:
		m.albedo_texture = load("res://art/materials/paint.svg")
		m.uv1_scale = Vector3(2.0, 2.0, 1.0)
	if emission != Color.BLACK:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = 1.6
	return m
"""
if old_m not in mascot:
    raise SystemExit("Mascot material factory did not match; no changes made.")
mascot = mascot.replace(old_m, new_m, 1)
mascot_path.write_text(mascot, encoding="utf-8")
print("Generated 7 original seamless material textures and assigned varied surfaces to environment props and mascot materials.")
