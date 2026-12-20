from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "scripts/game.gd"
s = p.read_text(encoding="utf-8")
if "func _build_room_404() -> void:" in s:
    print("Physical 3D room 404 already exists.")
    raise SystemExit(0)

old_wall = '\t_box_mesh(self, Vector3(34, 3.4, 0.35), Vector3(0, 1.5, -14), wall_mat)\n'
new_wall = '''\t# The north wall has a real opening into the hidden original-protocol room.
\t_box_mesh(self, Vector3(15.7, 3.4, 0.35), Vector3(-9.15, 1.5, -14), wall_mat)
\t_box_mesh(self, Vector3(15.7, 3.4, 0.35), Vector3(9.15, 1.5, -14), wall_mat)
\t_box_mesh(self, Vector3(12.0, 0.35, 9.0), Vector3(0, -0.2, -18.5), floor_mat)
\t_box_mesh(self, Vector3(12.0, 0.35, 9.0), Vector3(0, 3.35, -18.5), dark_wall)
\t_box_mesh(self, Vector3(0.35, 3.4, 9.0), Vector3(-6.0, 1.5, -18.5), wall_mat)
\t_box_mesh(self, Vector3(0.35, 3.4, 9.0), Vector3(6.0, 1.5, -18.5), wall_mat)
\t_box_mesh(self, Vector3(12.0, 3.4, 0.35), Vector3(0, 1.5, -23.0), wall_mat)
\t# Original steel frame and warning lamps around the sealed doorway.
\t_box_mesh(self, Vector3(0.18, 3.0, 0.22), Vector3(-1.48, 1.45, -14.05), dark_wall)
\t_box_mesh(self, Vector3(0.18, 3.0, 0.22), Vector3(1.48, 1.45, -14.05), dark_wall)
\t_box_mesh(self, Vector3(3.15, 0.18, 0.22), Vector3(0, 2.95, -14.05), dark_wall)
'''
if old_wall not in s:
    raise SystemExit("Original north wall anchor not found.")
s = s.replace(old_wall, new_wall, 1)

s = s.replace('''\t_add_interactable("hidden_room", "ДВЕРЬ 404", Vector3(0, 0.9, -13.1), Color("a83d35"))''',
              '''\t_add_interactable("hidden_room", "ДВЕРЬ 404", Vector3(-1.95, 0.9, -13.1), Color("a83d35"))
\t_add_interactable("protocol_terminal", "ТЕРМИНАЛ ИСХОДНОГО ПРОТОКОЛА", Vector3(0, 0.9, -18.2), Color("9d493d"))''', 1)
s = s.replace('''\t_add_room_furniture()
\t_build_restroom()''','''\t_add_room_furniture()
\t_build_restroom()
\t_build_room_404()''',1)
s = s.replace('''\t_add_sign("КОМНАТА 404", Vector3(0, 2.65, -13.5))''','''\t_add_sign("КОМНАТА 404", Vector3(0, 2.65, -13.5))
\t_add_sign("АРХИВ ЛИЧНОСТЕЙ", Vector3(0, 2.65, -22.5))''',1)

room_func = r'''
func _build_room_404() -> void:
	var steel := _mat(Color("30383a"), 0.42, 0.62)
	var old_paint := _mat(Color("55534a"), 0.9, 0.0)
	var glass := _mat(Color("17272a"), 0.16, 0.35, Color("17494b"))
	var amber := _mat(Color("9a6337"), 0.3, 0.2, Color("a84e1d"))
	var paper := _mat(Color("b9ad91"), 0.95)
	# A sealed archive room that predates the public office fit-out.
	_box_mesh(self, Vector3(11.5, 0.08, 8.5), Vector3(0, 0.02, -18.5), old_paint, false)
	for x in [-5.55, 5.55]:
		_box_mesh(self, Vector3(0.05, 2.3, 8.2), Vector3(x, 0.72, -18.5), steel, false)
	for z in [-15.2, -18.0, -21.0]:
		_box_mesh(self, Vector3(10.9, 0.045, 0.05), Vector3(0, 2.55, z), steel, false)
	# Central console, CRT display, tape deck and physical protocol reel.
	_box_mesh(self, Vector3(3.4, 0.95, 1.25), Vector3(0, 0.48, -19.2), steel)
	_box_mesh(self, Vector3(1.75, 1.18, 0.24), Vector3(0, 1.45, -19.55), old_paint)
	_box_mesh(self, Vector3(1.48, 0.88, 0.045), Vector3(0, 1.48, -19.70), glass, false)
	for i in range(7):
		_box_mesh(self, Vector3(1.25, 0.018, 0.012), Vector3(0, 1.17 + float(i) * 0.095, -19.73), amber if i == 3 else steel, false)
	_box_mesh(self, Vector3(0.9, 0.18, 0.58), Vector3(0, 1.05, -18.65), steel)
	for side in [-1.0, 1.0]:
		var reel := CylinderMesh.new()
		reel.top_radius = 0.22
		reel.bottom_radius = 0.22
		reel.height = 0.08
		var reel_node := MeshInstance3D.new()
		reel_node.mesh = reel
		reel_node.position = Vector3(side * 0.27, 1.18, -18.65)
		reel_node.rotation_degrees.x = 90
		reel_node.material_override = amber
		add_child(reel_node)
	# Filing shelves with numbered archive boxes and an old staff chair.
	for x in [-4.6, 4.6]:
		_box_mesh(self, Vector3(1.25, 2.1, 0.62), Vector3(x, 1.05, -18.0), steel)
		for y in [0.42, 0.94, 1.46, 1.94]:
			_box_mesh(self, Vector3(0.92, 0.34, 0.50), Vector3(x, y, -17.62), old_paint, false)
			_box_mesh(self, Vector3(0.34, 0.055, 0.025), Vector3(x, y, -17.34), paper, false)
	_box_mesh(self, Vector3(0.85, 0.14, 0.82), Vector3(0, 0.62, -16.7), old_paint)
	_box_mesh(self, Vector3(0.82, 0.8, 0.14), Vector3(0, 1.05, -16.35), steel)
	# Cable trays, exposed conduit and a red emergency beacon.
	for x in [-3.6, -2.8, 2.8, 3.6]:
		_cylinder(self, 0.045, 7.8, Vector3(x, 2.72, -18.5), steel)
	var beacon := OmniLight3D.new()
	beacon.position = Vector3(0, 2.55, -22.0)
	beacon.light_color = Color("a33a2f")
	beacon.light_energy = 0.72
	beacon.omni_range = 5.0
	beacon.shadow_enabled = false
	add_child(beacon)
	flicker_lights.append(beacon)
	beacon.set_meta("base_energy", 0.72)
	beacon.set_meta("phase", 5.1)
	_box_mesh(self, Vector3(0.75, 0.18, 0.12), Vector3(0, 2.7, -22.72), amber, false)
'''
anchor = '\nfunc _add_sign(label_text: String, pos: Vector3) -> void:\n'
if anchor not in s:
    raise SystemExit("Room 404 function insertion point not found.")
s = s.replace(anchor, "\n" + room_func + anchor, 1)

old_branch = '''\tif action_id == "hidden_room":
\t\tif clues.size() >= 4 and night_number >= 6:
\t\t\t_start_secret_level()
\t\telse:
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Электронный замок. Нужны фрагменты журнала и доступ шестой смены."}])
\t\treturn
'''
new_branch = '''\tif action_id == "hidden_room":
\t\tif clues.size() >= 4 and night_number >= 6:
\t\t\tshow_dialogue([
\t\t\t\t{"speaker":"ИВАН","text":"Замок снят. За дверью не кабинет — здесь старое оборудование, которое компания спрятала от всех проверок."},
\t\t\t\t{"speaker":"АСЯ","text":"Не выключай питание. Сначала найди терминал с исходным протоколом. Там объяснение того, что они сделали с нами."}
\t\t\t], Callable(self, "_enter_room_404"))
\t\telse:
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Электронный замок. Нужны четыре фрагмента записей и доступ шестой смены."}])
\t\treturn
\tif action_id == "protocol_terminal":
\t\tif night_number >= 6 and clues.size() >= 4:
\t\t\tshow_dialogue([
\t\t\t\t{"speaker":"ИВАН","text":"На экране исходный протокол. Хоппер не был маскотом — это система сохранения личности сотрудников."},
\t\t\t\t{"speaker":"HOPPER","text":"ПРОТОКОЛ НЕ ПРЕДНАЗНАЧЕН ДЛЯ УДАЛЕНИЯ. КАЖДЫЙ СОТРУДНИК ДОЛЖЕН ОСТАТЬСЯ ВНУТРИ."},
\t\t\t\t{"speaker":"АСЯ","text":"Теперь восстанови три фрагмента памяти. Только так запись станет полной."}
\t\t\t], Callable(self, "_start_secret_level"))
\t\telse:
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Терминал заблокирован. Нужны все четыре записи и доступ шестой смены."}])
\t\treturn
'''
if old_branch not in s:
    raise SystemExit("Hidden room interaction branch not found.")
s = s.replace(old_branch, new_branch, 1)

entry_anchor = '\nfunc _clue_text(id: String) -> String:\n'
entry_func = '''
func _enter_room_404() -> void:
\tplayer.global_position = Vector3(0, 0.0, -15.6)
\tplayer.rotation.y = 0.0
\tplayer.controls_locked = false
\tplayer.flashlight_on = false
\tplayer.flashlight.visible = false
\tplayer.set_flashlight_visual(false)
\tfor mascot in mascots:
\t\tmascot.visible = false

'''
if entry_anchor not in s:
    raise SystemExit("Room 404 entry insertion point not found.")
s = s.replace(entry_anchor, "\n" + entry_func + entry_anchor, 1)

p.write_text(s, encoding="utf-8")
print("Built a traversable original 3D room 404 and linked it to the secret-protocol sequence.")
