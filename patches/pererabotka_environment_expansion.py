from pathlib import Path
import sys

root = Path(sys.argv[1])
game_path = root / "scripts/game.gd"
s = game_path.read_text(encoding="utf-8")

# Open a deliberate entrance into the new restroom annex.
old = '''\tfor z in [-9.0, -2.0, 5.0]:
\t\t_box_mesh(self, Vector3(12.5, 3.0, 0.22), Vector3(-10.75, 1.35, z), wall_mat)
\t\t_box_mesh(self, Vector3(12.5, 3.0, 0.22), Vector3(10.75, 1.35, z), wall_mat)
\t\t_box_mesh(self, Vector3(4.0, 3.0, 0.22), Vector3(0, 1.35, z), dark_wall)
'''
new = '''\tfor z in [-9.0, -2.0, 5.0]:
\t\t_box_mesh(self, Vector3(12.5, 3.0, 0.22), Vector3(-10.75, 1.35, z), wall_mat)
\t\tif is_equal_approx(z, 5.0):
\t\t\t# Doorway to the newly built restroom; keep a clear 1.9 m opening.
\t\t\t_box_mesh(self, Vector3(5.8, 3.0, 0.22), Vector3(7.4, 1.35, z), wall_mat)
\t\t\t_box_mesh(self, Vector3(4.8, 3.0, 0.22), Vector3(15.1, 1.35, z), wall_mat)
\t\telse:
\t\t\t_box_mesh(self, Vector3(12.5, 3.0, 0.22), Vector3(10.75, 1.35, z), wall_mat)
\t\t_box_mesh(self, Vector3(4.0, 3.0, 0.22), Vector3(0, 1.35, z), dark_wall)
'''
if old not in s:
    raise SystemExit("Interior partition block was not found; refusing unsafe edit.")
s = s.replace(old, new, 1)

# Remove two desks and their chairs from the room repurposed as a restroom.
s = s.replace('''for pos in [Vector3(-12, 0, -3), Vector3(-8, 0, -3), Vector3(-12, 0, 3), Vector3(-8, 0, 3), Vector3(8, 0, 8), Vector3(12, 0, 8)]:''',
              '''for pos in [Vector3(-12, 0, -3), Vector3(-8, 0, -3), Vector3(-12, 0, 3), Vector3(-8, 0, 3)]:''', 1)
s = s.replace('''for pos in [Vector3(-12, 0, -1.65), Vector3(-8, 0, -1.65), Vector3(-12, 0, 4.35), Vector3(-8, 0, 4.35), Vector3(8, 0, 9.8), Vector3(12, 0, 9.8)]:''',
              '''for pos in [Vector3(-12, 0, -1.65), Vector3(-8, 0, -1.65), Vector3(-12, 0, 4.35), Vector3(-8, 0, 4.35)]:''', 1)

needle = '\t_add_room_furniture()\n'
if needle not in s:
    raise SystemExit("Furniture call not found.")
s = s.replace(needle, needle + '\t_build_restroom()\n', 1)

sign_needle = '\t_add_sign("КОМНАТА 404", Vector3(0, 2.65, -13.5))\n'
if sign_needle not in s:
    raise SystemExit("Map sign insertion point not found.")
s = s.replace(sign_needle, sign_needle + '\t_add_sign("САНУЗЕЛ", Vector3(12.4, 2.55, 5.55))\n', 1)

# The restroom is an original HOPPER employee washroom: pale institutional tile,
# aged brass details, cracked mirror, two private cubicles and working-looking fixtures.
anchor = '\nfunc _add_sign(label_text: String, pos: Vector3) -> void:\n'
restroom = r'''
func _build_restroom() -> void:
	var tile := _mat(Color("b9b8aa"), 0.78, 0.0)
	var tile_dark := _mat(Color("777f7d"), 0.68, 0.08)
	var grout := _mat(Color("555e5d"), 0.92)
	var porcelain := _mat(Color("d4d0c3"), 0.22, 0.0)
	var porcelain_shadow := _mat(Color("8e9692"), 0.35, 0.12)
	var chrome := _mat(Color("aeb7b4"), 0.18, 0.82)
	var mirror := _mat(Color("7f8988"), 0.08, 0.88)
	var wood := _mat(Color("51483e"), 0.72, 0.0)
	var paper_mat := _mat(Color("d9d0b9"))
	var warning := _mat(Color("8b3e34"), 0.55, 0.1, Color("35100d"))

	# Enclosed annex with a visible open doorway facing the corridor.
	_box_mesh(self, Vector3(3.1, 3.0, 0.18), Vector3(10.05, 1.35, 6.05), tile_dark)
	_box_mesh(self, Vector3(3.1, 3.0, 0.18), Vector3(14.95, 1.35, 6.05), tile_dark)
	_box_mesh(self, Vector3(0.18, 3.0, 7.3), Vector3(8.55, 1.35, 9.7), tile_dark)
	_box_mesh(self, Vector3(0.18, 3.0, 7.3), Vector3(16.45, 1.35, 9.7), tile_dark)
	_box_mesh(self, Vector3(8.0, 3.0, 0.18), Vector3(12.5, 1.35, 13.35), tile_dark)
	_box_mesh(self, Vector3(8.0, 0.08, 7.3), Vector3(12.5, 0.015, 9.7), tile, false)
	# Tile grid in the floor; thin grout strips create readable scale without texture assets.
	for x in range(9):
		_box_mesh(self, Vector3(0.025, 0.012, 7.0), Vector3(8.9 + x * 0.9, 0.07, 9.7), grout, false)
	for z in range(8):
		_box_mesh(self, Vector3(7.7, 0.012, 0.025), Vector3(12.5, 0.07, 6.35 + z * 0.9), grout, false)
	# Lower wall wainscot, upper stained plaster and a continuous brass trim.
	for z in [6.22, 13.18]:
		_box_mesh(self, Vector3(7.65, 1.12, 0.08), Vector3(12.5, 0.72, z), tile, false)
		_box_mesh(self, Vector3(7.65, 0.045, 0.10), Vector3(12.5, 1.32, z), chrome, false)
	for x in [8.68, 16.32]:
		_box_mesh(self, Vector3(0.08, 1.12, 7.0), Vector3(x, 0.72, 9.7), tile, false)
		_box_mesh(self, Vector3(0.10, 0.045, 7.0), Vector3(x, 1.32, 9.7), chrome, false)

	# Two original compact cubicles with heavy doors, metal feet and privacy gaps.
	for i in range(2):
		var cx := 9.95 + float(i) * 2.25
		_box_mesh(self, Vector3(0.08, 2.05, 2.5), Vector3(cx - 0.95, 1.02, 11.55), tile_dark)
		_box_mesh(self, Vector3(1.9, 2.05, 0.08), Vector3(cx, 1.02, 10.28), tile_dark)
		_box_mesh(self, Vector3(1.72, 1.82, 0.10), Vector3(cx, 1.03, 11.48), wood)
		_box_mesh(self, Vector3(0.13, 0.13, 0.06), Vector3(cx + 0.63, 1.12, 11.40), chrome, false)
		_box_mesh(self, Vector3(1.75, 0.06, 0.08), Vector3(cx, 2.08, 11.48), chrome, false)
		# Toilet pedestal, bowl, seat and flush pipe.
		_box_mesh(self, Vector3(0.48, 0.48, 0.52), Vector3(cx, 0.34, 12.45), porcelain)
		var bowl := _cylinder(self, 0.28, 0.24, Vector3(cx, 0.70, 12.45), porcelain)
		bowl.scale = Vector3(1.0, 0.75, 1.2)
		var seat := TorusMesh.new()
		seat.inner_radius = 0.17
		seat.outer_radius = 0.25
		seat.rings = 12
		seat.ring_segments = 24
		var seat_node := MeshInstance3D.new()
		seat_node.mesh = seat
		seat_node.position = Vector3(cx, 0.84, 12.45)
		seat_node.rotation_degrees.x = 90
		seat_node.material_override = chrome
		add_child(seat_node)
		_box_mesh(self, Vector3(0.42, 0.52, 0.16), Vector3(cx, 1.15, 12.82), porcelain)
		_box_mesh(self, Vector3(0.26, 0.05, 0.05), Vector3(cx, 1.18, 12.72), chrome, false)
		_cylinder(self, 0.035, 0.46, Vector3(cx, 1.05, 13.02), chrome)

	# Long washbasin counter with three distinct sinks, taps, drains and a cracked mirror.
	_box_mesh(self, Vector3(5.9, 0.18, 0.72), Vector3(13.0, 1.02, 7.15), wood)
	for x in [10.9, 13.0, 15.1]:
		_box_mesh(self, Vector3(1.42, 0.18, 0.68), Vector3(x, 1.16, 7.15), porcelain)
		_box_mesh(self, Vector3(0.82, 0.10, 0.40), Vector3(x, 1.28, 7.15), porcelain_shadow, false)
		_cylinder(self, 0.045, 0.32, Vector3(x, 1.48, 6.93), chrome)
		_cylinder(self, 0.035, 0.16, Vector3(x, 1.62, 7.02), chrome)
		_cylinder(self, 0.06, 0.035, Vector3(x, 1.28, 7.15), chrome)
		_box_mesh(self, Vector3(0.18, 0.12, 0.05), Vector3(x - 0.28, 1.42, 6.91), warning, false)
		_box_mesh(self, Vector3(0.18, 0.12, 0.05), Vector3(x + 0.28, 1.42, 6.91), warning, false)
	_box_mesh(self, Vector3(5.8, 1.08, 0.08), Vector3(13.0, 2.15, 6.38), mirror, false)
	# Deliberate fracture lines and one missing mirror corner: authored geometry, not a copied asset.
	for i in range(5):
		_box_mesh(self, Vector3(0.018, 0.82 - i * 0.08, 0.025), Vector3(11.45 + i * 0.28, 2.12, 6.31), chrome, false)
	_box_mesh(self, Vector3(0.62, 0.06, 0.04), Vector3(15.35, 2.68, 6.31), tile_dark, false)

	# Wall-mounted dryer, paper dispenser, waste bin, exposed pipes and ventilation grille.
	_box_mesh(self, Vector3(0.46, 0.72, 0.25), Vector3(15.72, 1.48, 9.05), porcelain_shadow)
	_box_mesh(self, Vector3(0.24, 0.10, 0.08), Vector3(15.72, 1.62, 8.90), chrome, false)
	_box_mesh(self, Vector3(0.34, 0.48, 0.20), Vector3(8.95, 1.42, 7.45), tile_dark)
	_box_mesh(self, Vector3(0.22, 0.035, 0.04), Vector3(8.95, 1.56, 7.32), paper_mat, false)
	_cylinder(self, 0.23, 0.52, Vector3(15.55, 0.34, 12.35), tile_dark)
	_box_mesh(self, Vector3(1.1, 0.52, 0.08), Vector3(12.5, 2.48, 13.20), tile_dark, false)
	for i in range(8):
		_box_mesh(self, Vector3(0.055, 0.36, 0.035), Vector3(12.05 + i * 0.13, 2.48, 13.14), chrome, false)
	for x in [8.85, 16.12]:
		_cylinder(self, 0.045, 2.7, Vector3(x, 1.45, 8.9), chrome)
		_cylinder(self, 0.045, 2.7, Vector3(x, 1.45, 12.0), chrome)

	# Original HOPPER staff notice and a weak, flickering ceiling lamp.
	var notice := Label3D.new()
	notice.text = "СОТРУДНИКИ: ОСТАВЛЯЙТЕ ПОМЕЩЕНИЕ ЧИСТЫМ"
	notice.position = Vector3(12.5, 2.30, 6.17)
	notice.font_size = 16
	notice.modulate = Color("b8ad91")
	notice.outline_size = 3
	notice.outline_modulate = Color("242522")
	add_child(notice)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(12.5, 2.72, 9.6)
	lamp.light_color = Color("d8d0b4")
	lamp.light_energy = 0.42
	lamp.omni_range = 5.2
	lamp.shadow_enabled = false
	add_child(lamp)
	flicker_lights.append(lamp)
	lamp.set_meta("base_energy", 0.42)
	lamp.set_meta("phase", 2.4)
'''
if anchor not in s:
    raise SystemExit("Could not find function insertion anchor.")
s = s.replace(anchor, "\n" + restroom + anchor, 1)

# Return-to-menu must switch cameras back to the menu scene.
needle = '''func _return_to_menu() -> void:
\tInput.mouse_mode = Input.MOUSE_MODE_VISIBLE
'''
replacement = '''func _return_to_menu() -> void:
\tInput.mouse_mode = Input.MOUSE_MODE_VISIBLE
\tif menu_camera != null:
\t\tmenu_camera.current = true
'''
if needle not in s:
    raise SystemExit("Return-to-menu camera hook not found.")
s = s.replace(needle, replacement, 1)

game_path.write_text(s, encoding="utf-8")
print("Added original HOPPER restroom annex with cubicles, sinks, mirrors, pipes, signage and lighting; fixed menu camera return.")
