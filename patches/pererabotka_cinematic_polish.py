#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(sys.argv[1])
game_path = root / 'scripts' / 'game.gd'
game = game_path.read_text(encoding='utf-8')

anchor = 'var newspaper_panel: Panel\n'
addition = '''var newspaper_panel: Panel
var park_phone_prop: MeshInstance3D
var park_lamp_light: OmniLight3D
var park_camera_home := Vector3.ZERO
var shop_camera_home := Vector3.ZERO
var intro_can_root: Node3D
'''
if 'var park_phone_prop: MeshInstance3D' not in game:
    if anchor not in game:
        raise SystemExit('Could not find cinematic state insertion point')
    game = game.replace(anchor, addition, 1)

process_anchor = '\tambient_clock += delta\n'
process_add = '''\tambient_clock += delta
	if mode == "cinematic_intro":
		if is_instance_valid(park_phone_prop):
			park_phone_prop.rotation.z = -0.5 + sin(ambient_clock * 1.8) * 0.025
		if is_instance_valid(park_lamp_light):
			park_lamp_light.light_energy = 0.72 + sin(ambient_clock * 1.15) * 0.035
		if is_instance_valid(park_camera):
			park_camera.position = park_camera_home + Vector3(sin(ambient_clock * 0.22) * 0.075, sin(ambient_clock * 0.31) * 0.025, 0.0)
		if is_instance_valid(shop_camera):
			shop_camera.position = shop_camera_home + Vector3(sin(ambient_clock * 0.18) * 0.045, sin(ambient_clock * 0.26) * 0.018, 0.0)
		if is_instance_valid(intro_can_root):
			intro_can_root.rotation.y = sin(ambient_clock * 0.45) * 0.035
'''
if 'park_camera.position = park_camera_home' not in game:
    if process_anchor not in game:
        raise SystemExit('Could not find _process insertion point')
    game = game.replace(process_anchor, process_add, 1)

phone_line = '\t_park_box(park_root, Vector3(0.045, 0.12, 0.018), Vector3(0.39, 1.56, -0.14), dark, Vector3(0, 0, -0.15))\n'
phone_new = '\tpark_phone_prop = _park_box(park_root, Vector3(0.045, 0.12, 0.018), Vector3(0.39, 1.56, -0.14), dark, Vector3(0, 0, -0.5))\n'
if 'park_phone_prop = _park_box' not in game:
    if phone_line not in game:
        raise SystemExit('Could not find phone prop line')
    game = game.replace(phone_line, phone_new, 1)

lamp_line = '\tpark_root.add_child(lamp)\n'
if 'park_lamp_light = lamp' not in game:
    if lamp_line not in game:
        raise SystemExit('Could not find park lamp insertion point')
    game = game.replace(lamp_line, '\tpark_lamp_light = lamp\n' + lamp_line, 1)

camera_lines = '\tpark_camera.current = false\n\tshop_camera.current = false\n'
if 'park_camera_home = park_camera.position' not in game:
    if camera_lines not in game:
        raise SystemExit('Could not find camera initialization lines')
    game = game.replace(camera_lines, '\tpark_camera_home = park_camera.position\n\tshop_camera_home = shop_camera.position\n' + camera_lines, 1)

store_anchor = '\t_park_box(park_root, Vector3(7.5, 0.48, 0.20), Vector3(-7.0, 4.25, -6.72), dark)\n'
can_code = '''\t_park_box(park_root, Vector3(7.5, 0.48, 0.20), Vector3(-7.0, 4.25, -6.72), dark)
	intro_can_root = Node3D.new()
	intro_can_root.position = Vector3(-4.75, 0.42, -5.75)
	park_root.add_child(intro_can_root)
	_park_cylinder(intro_can_root, 0.105, 0.34, Vector3.ZERO, _park_material(Color("9b3d32"), 0.34))
	_park_cylinder(intro_can_root, 0.108, 0.025, Vector3(0, 0.18, 0), _park_material(Color("b8b8ad"), 0.28))
	_park_cylinder(intro_can_root, 0.105, 0.018, Vector3(0, -0.18, 0), _park_material(Color("777b76"), 0.4))
	var can_label := Label3D.new()
	can_label.text = "VOLT\\nENERGY"
	can_label.position = Vector3(0, 0.015, -0.108)
	can_label.font_size = 22
	can_label.modulate = Color("eee2c9")
	can_label.outline_size = 3
	can_label.outline_modulate = Color("361b18")
	intro_can_root.add_child(can_label)
'''
if 'intro_can_root = Node3D.new()' not in game:
    if store_anchor not in game:
        raise SystemExit('Could not find store sign insertion point')
    game = game.replace(store_anchor, can_code, 1)

game_path.write_text(game, encoding='utf-8')
print('Added lightweight cinematic motion, park lamp pulse, and original VOLT energy drink prop.')
