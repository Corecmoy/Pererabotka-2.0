from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "scripts/game.gd"
s = p.read_text(encoding="utf-8")

# New state.
if "var badge_returned := false" not in s:
    s = s.replace("var day_time_left := 38.0\n", """var day_time_left := 0.0
var badge_returned := false
var dawn_overlay: ColorRect
var sun_light: DirectionalLight3D
var guard_remains_root: Node3D
var guard_remains_seen := false
""", 1)

# Expand the floor without moving the original office.
s = s.replace("Vector3(34, 0.35, 28), Vector3(0, -0.2, 0)", "Vector3(58, 0.35, 54), Vector3(0, -0.2, 0)", 1)
s = s.replace("Vector3(34, 0.35, 28), Vector3(0, 3.35, 0)", "Vector3(58, 0.35, 54), Vector3(0, 3.35, 0)", 1)
s = s.replace("""\t_box_mesh(self, Vector3(34, 3.4, 0.35), Vector3(0, 1.5, 14), wall_mat)
\t_box_mesh(self, Vector3(0.35, 3.4, 28), Vector3(-17, 1.5, 0), wall_mat)
\t_box_mesh(self, Vector3(0.35, 3.4, 28), Vector3(17, 1.5, 0), wall_mat)
""", """\t# New south exit opening, east/west wings and a deeper north service corridor.
\t_box_mesh(self, Vector3(27.5, 3.4, 0.35), Vector3(-15.25, 1.5, 27), wall_mat)
\t_box_mesh(self, Vector3(27.5, 3.4, 0.35), Vector3(15.25, 1.5, 27), wall_mat)
\t_box_mesh(self, Vector3(3.0, 0.45, 0.35), Vector3(0, 3.05, 27), wall_mat)
\t_box_mesh(self, Vector3(0.35, 3.4, 54), Vector3(-29, 1.5, 0), wall_mat)
\t_box_mesh(self, Vector3(0.35, 3.4, 54), Vector3(29, 1.5, 0), wall_mat)
\t_box_mesh(self, Vector3(58, 3.4, 0.35), Vector3(0, 1.5, -27), wall_mat)
""", 1)

# Save the sun reference so lighting can switch at dawn.
s = s.replace("""\tvar sun := DirectionalLight3D.new()
\tsun.rotation_degrees = Vector3(-52, -28, 0)
\tsun.light_color = Color("8b98a5")
\tsun.light_energy = 0.18
\tsun.shadow_enabled = false
\tadd_child(sun)
""", """\tsun_light = DirectionalLight3D.new()
\tsun_light.rotation_degrees = Vector3(-52, -28, 0)
\tsun_light.light_color = Color("8b98a5")
\tsun_light.light_energy = 0.18
\tsun_light.shadow_enabled = false
\tadd_child(sun_light)
""", 1)

# Call the added east/west wings from the map builder.
anchor = '\t_add_interactable("task_fuse", "ЩИТОК ПИТАНИЯ", Vector3(-13.7, 0.9, 10.5), Color("b65b42"))\n'
if "func _build_expanded_wings() -> void:" not in s:
    if anchor not in s:
        raise SystemExit("Expanded map insertion point missing")
    s = s.replace(anchor, "\t_build_expanded_wings()\n" + anchor, 1)
    wing = r'''
func _build_expanded_wings() -> void:
	var floor_mat := _mat(Color("777d79"), 0.92)
	var wall := _mat(Color("85877d"), 0.88)
	var steel := _mat(Color("343d40"), 0.52, 0.48)
	var blue := _mat(Color("53666a"), 0.82)
	var brass := _mat(Color("9a7045"), 0.52, 0.18, Color("4d2d12"))
	var paper := _mat(Color("b8ad91"), 0.96)
	# East wing: lockers, laundry and utility cabinets.
	_box_mesh(self, Vector3(11.5, 0.12, 24.0), Vector3(23.0, -0.015, 0.0), floor_mat, false)
	_box_mesh(self, Vector3(0.18, 3.0, 24.0), Vector3(28.7, 1.35, 0.0), wall)
	_box_mesh(self, Vector3(11.5, 3.0, 0.18), Vector3(23.0, 1.35, -12.0), wall)
	_box_mesh(self, Vector3(11.5, 3.0, 0.18), Vector3(23.0, 1.35, 12.0), wall)
	_box_mesh(self, Vector3(0.16, 2.8, 8.0), Vector3(18.0, 1.25, -8.0), wall)
	_box_mesh(self, Vector3(0.16, 2.8, 8.0), Vector3(18.0, 1.25, 8.0), wall)
	for z in [-8.7, -6.5, -4.3, 4.3, 6.5, 8.7]:
		_box_mesh(self, Vector3(0.78, 1.95, 1.72), Vector3(26.9, 1.0, z), steel)
		for y in [0.55, 0.78, 1.0, 1.22, 1.44]:
			_box_mesh(self, Vector3(0.025, 0.025, 0.78), Vector3(26.48, y, z), blue, false)
		_box_mesh(self, Vector3(0.035, 0.12, 0.08), Vector3(26.43, 1.0, z + 0.55), brass, false)
	for z in [-9.0, -5.7, -2.4]:
		_box_mesh(self, Vector3(1.05, 1.25, 1.0), Vector3(20.0, 0.63, z), steel)
		var porthole := TorusMesh.new()
		porthole.inner_radius = 0.22
		porthole.outer_radius = 0.31
		var ring := MeshInstance3D.new()
		ring.mesh = porthole
		ring.position = Vector3(19.43, 0.72, z)
		ring.rotation.y = PI * 0.5
		ring.material_override = brass
		add_child(ring)
	# West wing: first-aid room, records overflow and maintenance workshop.
	_box_mesh(self, Vector3(11.5, 0.12, 24.0), Vector3(-23.0, -0.015, 0.0), floor_mat, false)
	_box_mesh(self, Vector3(0.18, 3.0, 24.0), Vector3(-28.7, 1.35, 0.0), wall)
	_box_mesh(self, Vector3(11.5, 3.0, 0.18), Vector3(-23.0, 1.35, -12.0), wall)
	_box_mesh(self, Vector3(11.5, 3.0, 0.18), Vector3(-23.0, 1.35, 12.0), wall)
	_box_mesh(self, Vector3(0.16, 2.8, 8.0), Vector3(-18.0, 1.25, -8.0), wall)
	_box_mesh(self, Vector3(0.16, 2.8, 8.0), Vector3(-18.0, 1.25, 8.0), wall)
	_box_mesh(self, Vector3(2.4, 0.18, 0.92), Vector3(-25.5, 0.78, -8.0), paper)
	_box_mesh(self, Vector3(1.1, 1.8, 0.25), Vector3(-20.0, 0.95, -9.5), blue)
	_box_mesh(self, Vector3(3.2, 0.16, 1.05), Vector3(-24.2, 0.92, 7.8), steel)
	_box_mesh(self, Vector3(3.0, 1.35, 0.10), Vector3(-24.2, 1.62, 8.4), wall)
	for i in range(7):
		_box_mesh(self, Vector3(0.06, 0.42, 0.06), Vector3(-25.35 + i * 0.38, 1.65, 8.30), brass if i % 2 == 0 else steel, false)
	for x in [-27.0, -24.0, -21.0]:
		_box_mesh(self, Vector3(0.95, 2.0, 0.62), Vector3(x, 1.0, 1.5), steel)
	# Lighting, signage and evidence points in the new wings.
	for pos in [Vector3(22.5, 2.82, -8.5), Vector3(22.5, 2.82, 0.0), Vector3(22.5, 2.82, 8.5), Vector3(-22.5, 2.82, -8.5), Vector3(-22.5, 2.82, 0.0), Vector3(-22.5, 2.82, 8.5)]:
		var lamp := OmniLight3D.new()
		lamp.position = pos
		lamp.light_color = Color("c4b99e")
		lamp.light_energy = 0.34
		lamp.omni_range = 5.2
		lamp.shadow_enabled = false
		lamp.set_meta("base_energy", 0.34)
		lamp.set_meta("phase", randf_range(0.0, TAU))
		flicker_lights.append(lamp)
		add_child(lamp)
	_add_sign("РАЗДЕВАЛКА", Vector3(23.5, 2.55, -10.8))
	_add_sign("ПРАЧЕЧНАЯ", Vector3(20.0, 2.55, -1.0))
	_add_sign("МЕДПУНКТ", Vector3(-23.0, 2.55, -10.8))
	_add_sign("МАСТЕРСКАЯ", Vector3(-24.0, 2.55, 10.8))
	_add_interactable("guard_report", "ОТЧЁТ ПРОШЛОГО ОХРАННИКА", Vector3(-24.0, 0.9, -7.0), Color("9a4c3f"))
	_add_interactable("maintenance_log", "ЖУРНАЛ МАСТЕРСКОЙ", Vector3(-24.0, 0.9, 6.8), Color("a58f6d"))
	# Bright exit vestibule. The actual exit remains locked until the pass is returned.
	_box_mesh(self, Vector3(7.0, 0.12, 5.0), Vector3(0, -0.015, 24.2), floor_mat, false)
	_box_mesh(self, Vector3(0.18, 2.8, 4.8), Vector3(-3.5, 1.25, 24.2), wall)
	_box_mesh(self, Vector3(0.18, 2.8, 4.8), Vector3(3.5, 1.25, 24.2), wall)
	var exit_light := OmniLight3D.new()
	exit_light.position = Vector3(0, 2.25, 25.0)
	exit_light.light_color = Color("fff5dc")
	exit_light.light_energy = 1.8
	exit_light.omni_range = 10.0
	exit_light.shadow_enabled = false
	add_child(exit_light)
	_add_sign("ВЫХОД / СДАЧА ПРОПУСКА", Vector3(0, 2.45, 22.0))
	_add_interactable("badge_return", "СДАТЬ ПРОПУСК НА РЕСЕПШЕН", Vector3(-11.0, 0.9, -10.4), Color("c4a477"))
	_add_interactable("day_exit", "ВЫХОД ИЗ HOPPER", Vector3(0, 0.9, 24.5), Color("e8e2cf"))
'''
    func_anchor = "\nfunc _add_room_furniture() -> void:\n"
    if func_anchor not in s:
        raise SystemExit("Wing function insertion point missing")
    s = s.replace(func_anchor, "\n" + wing + func_anchor, 1)

# Third-night discovery in the restroom: a restrained, non-graphic body silhouette.
if "func _build_guard_remains() -> void:" not in s:
    s = s.replace("\t_build_restroom()\n", "\t_build_restroom()\n\t_build_guard_remains()\n", 1)
    corpse = r'''
func _build_guard_remains() -> void:
	guard_remains_root = Node3D.new()
	guard_remains_root.name = "PreviousGuardDiscovery"
	guard_remains_root.position = Vector3(8.78, 0.0, 9.55)
	guard_remains_root.rotation.y = PI * 0.5
	add_child(guard_remains_root)
	var uniform := _mat(Color("20282b"), 0.98)
	var skin := _mat(Color("77736b"), 0.98)
	var rust := _mat(Color("3b1715"), 0.98)
	var torso := BoxMesh.new()
	torso.size = Vector3(0.62, 0.88, 0.24)
	var torso_node := MeshInstance3D.new()
	torso_node.mesh = torso
	torso_node.position = Vector3(0, 1.48, 0)
	torso_node.material_override = uniform
	guard_remains_root.add_child(torso_node)
	var head := SphereMesh.new()
	head.radius = 0.22
	head.height = 0.43
	var head_node := MeshInstance3D.new()
	head_node.mesh = head
	head_node.position = Vector3(0.02, 2.12, 0.03)
	head_node.rotation.z = -0.35
	head_node.material_override = skin
	guard_remains_root.add_child(head_node)
	for side in [-1.0, 1.0]:
		var arm := CapsuleMesh.new()
		arm.radius = 0.105
		arm.height = 0.78
		var arm_node := MeshInstance3D.new()
		arm_node.mesh = arm
		arm_node.position = Vector3(side * 0.58, 1.63, 0)
		arm_node.rotation.z = side * -1.48
		arm_node.material_override = uniform
		guard_remains_root.add_child(arm_node)
		var leg := CapsuleMesh.new()
		leg.radius = 0.12
		leg.height = 0.72
		var leg_node := MeshInstance3D.new()
		leg_node.mesh = leg
		leg_node.position = Vector3(side * 0.16, 0.68, 0)
		leg_node.material_override = uniform
		guard_remains_root.add_child(leg_node)
	var stain := SphereMesh.new()
	stain.radius = 0.36
	stain.height = 0.025
	var stain_node := MeshInstance3D.new()
	stain_node.mesh = stain
	stain_node.position = Vector3(0, 0.44, -0.08)
	stain_node.scale = Vector3(1.6, 1.0, 0.72)
	stain_node.material_override = rust
	guard_remains_root.add_child(stain_node)
	var notice := Label3D.new()
	notice.text = "ОХРАНА №04 — НЕ ВЫЗЫВАТЬ ПО РАЦИИ"
	notice.position = Vector3(0, 2.55, -0.05)
	notice.font_size = 16
	notice.modulate = Color("b7a58a")
	notice.outline_size = 4
	notice.outline_modulate = Color("171b1c")
	guard_remains_root.add_child(notice)
	guard_remains_root.visible = false
	_add_interactable("guard_remains", "ОСМОТРЕТЬ ТЕЛО ОХРАННИКА", Vector3(9.55, 0.95, 9.55), Color("8e4038"))
'''
    anchor = "\nfunc _build_room_404() -> void:\n"
    if anchor not in s:
        raise SystemExit("Guard discovery insertion point missing")
    s = s.replace(anchor, "\n" + corpse + anchor, 1)

# Dawn lighting, including a warm sky and brighter practical lamps.
if "func _set_dawn_lighting(is_day: bool)" not in s:
    s = s.replace("\nfunc _mat(color: Color", r'''
func _set_dawn_lighting(is_day: bool) -> void:
	if environment == null or environment.environment == null:
		return
	var env := environment.environment
	var sky_material := env.sky.sky_material as ProceduralSkyMaterial
	if is_day:
		if sky_material != null:
			sky_material.sky_top_color = Color("8ca5b3")
			sky_material.sky_horizon_color = Color("e0cba9")
			sky_material.ground_bottom_color = Color("666b68")
			sky_material.ground_horizon_color = Color("c4b9a2")
		env.ambient_light_color = Color("d6cbb2")
		env.ambient_light_energy = 0.72
		env.fog_light_color = Color("b7b5a8")
		env.fog_density = 0.006
		env.adjustment_contrast = 1.02
		env.adjustment_saturation = 0.9
		if sun_light != null:
			sun_light.light_color = Color("fff0d2")
			sun_light.light_energy = 0.78
	else:
		if sky_material != null:
			sky_material.sky_top_color = Color("10171c")
			sky_material.sky_horizon_color = Color("242629")
			sky_material.ground_bottom_color = Color("080b0e")
			sky_material.ground_horizon_color = Color("1b2024")
		env.ambient_light_color = Color("78818a")
		env.ambient_light_energy = [0.28, 0.22, 0.25][graphics_quality]
		env.fog_light_color = Color("151b20")
		env.fog_density = 0.018
		env.adjustment_contrast = 1.18
		env.adjustment_saturation = 0.72
		if sun_light != null:
			sun_light.light_color = Color("8b98a5")
			sun_light.light_energy = 0.18
	for lamp in flicker_lights:
		if is_instance_valid(lamp):
			var base := float(lamp.get_meta("base_energy", 0.38))
			lamp.light_energy = base * (1.45 if is_day else 1.0)

func _mat(color: Color''', 1)

# Create a white full-screen transition above the HUD.
if "dawn_overlay = ColorRect.new()" not in s:
    marker = "\t_build_pause_layer(layer)\n\t_build_puzzle_layer(layer)\n"
    if marker not in s:
        raise SystemExit("White transition UI insertion point missing")
    s = s.replace(marker, marker + """\tdawn_overlay = ColorRect.new()
\tdawn_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
\tdawn_overlay.color = Color("ffffff")
\tdawn_overlay.modulate.a = 0.0
\tdawn_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
\tdawn_overlay.z_index = 50
\thud.add_child(dawn_overlay)
""", 1)

# Morning is walkable and does not auto-advance after 38 seconds.
s = s.replace("""\tif mode == "day" and not dialogue_active:
\t\tday_time_left -= delta
\t\tif day_time_left <= 0.0:
\t\t\t_start_night(next_night_number)
\t\telse:
\t\t\t_update_hud()
""", """\tif mode == "day" and not dialogue_active:
\t\t_update_hud()
""", 1)
s = s.replace("""\t\t\tceiling_light.light_energy = base_energy * pulse
""", """\t\t\tceiling_light.light_energy = base_energy * pulse * (1.45 if mode == "day" else 1.0)
""", 1)
s = s.replace("""\tif mode == "day":
\t\tclock_label.text = "ДНЕВНОЙ ПЕРЕРЫВ  |  00:%02d" % maxi(0, int(ceil(day_time_left)))
\t\tif player != null:
\t\t\tplayer.set_watch_time("ДЕНЬ")
\t\tpower_label.text = "ПИТАНИЕ  %d%%" % int(power)
\t\ttask_label.text = "ПОГОВОРИТЬ С БОРИСОМ И АСЕЙ"
\t\treturn
""", """\tif mode == "day":
\t\tclock_label.text = "HOPPER INC.  |  УТРО"
\t\tif player != null:
\t\t\tplayer.set_watch_time("06:00")
\t\tpower_label.text = "СМЕНА ЗАВЕРШЕНА"
\t\ttask_label.text = "СДАЙТЕ ПРОПУСК" if not badge_returned else "НАПРАВЛЯЙТЕСЬ К ВЫХОДУ"
\t\treturn
""", 1)

# Show the remains from night 3; keep badge and exit interactions hidden at night.
s = s.replace("""func _start_night(number: int, restore: bool = false) -> void:
\tnight_number = number
\tmode = "night"
""", """func _start_night(number: int, restore: bool = false) -> void:
\tnight_number = number
\tmode = "night"
\tbadge_returned = false
\t_set_dawn_lighting(false)
\tif guard_remains_root != null:
\t\tguard_remains_root.visible = number >= 3
\tfor interactable in get_tree().get_nodes_in_group("interactable"):
\t\tif interactable is Node3D:
\t\t\tvar action := str(interactable.get("action_id"))
\t\t\tif action == "guard_remains":
\t\t\t\tinteractable.visible = number >= 3
\t\t\t\tinteractable.set("collision_layer", 1 if number >= 3 else 0)
\t\t\t\tinteractable.set("collision_mask", 1 if number >= 3 else 0)
\t\t\telif action in ["badge_return", "day_exit"]:
\t\t\t\tinteractable.visible = false
\t\t\t\tinteractable.set("collision_layer", 0)
\t\t\t\tinteractable.set("collision_mask", 0)
""", 1)

# New campaign resets discovery.
s = s.replace("""\tclues.clear()
\tcompleted_tasks.clear()
\tpower = 100.0
""", """\tclues.clear()
\tcompleted_tasks.clear()
\tguard_remains_seen = false
\tbadge_returned = false
\tpower = 100.0
""", 1)

# Dawn-only objectives.
s = s.replace("""\tif mode == "day":
\t\tif action_id == "npc_boris":
""", """\tif mode == "day":
\t\tif action_id == "badge_return":
\t\t\tif badge_returned:
\t\t\t\tshow_dialogue([{"speaker":"РЕСЕПШЕН","text":"ПРОПУСК УЖЕ ПРИНЯТ. ВЫХОД ОТКРЫТ."}])
\t\t\telse:
\t\t\t\tbadge_returned = true
\t\t\t\tinventory_items.erase("ПРОПУСК №13")
\t\t\t\t_add_inventory_item("ПРОПУСК СДАН")
\t\t\t\t_refresh_inventory()
\t\t\t\tshow_dialogue([
\t\t\t\t\t{"speaker":"РЕСЕПШЕН","text":"ПРОПУСК №13 ПРИНЯТ. СПАСИБО ЗА СЛУЖБУ. ВАША СЛЕДУЮЩАЯ СМЕНА УЖЕ ЗАРЕГИСТРИРОВАНА."},
\t\t\t\t\t{"speaker":"ИВАН","text":"Я отработал шесть часов, а система уже записала меня на следующую ночь. Даже не спросили, согласен ли я."},
\t\t\t\t\t{"speaker":"АСЯ","text":"Посмотри на табло выхода. Если там появится твоё имя — не задерживайся."}
\t\t\t\t])
\t\t\t_update_hud()
\t\t\treturn
\t\tif action_id == "day_exit":
\t\t\tif not badge_returned:
\t\t\t\tshow_dialogue([{"speaker":"СИСТЕМА HOPPER","text":"ВЫХОД ЗАПРЕЩЁН. СНАЧАЛА СДАЙТЕ ИМЕННОЙ ПРОПУСК НА РЕСЕПШЕН."}])
\t\t\telse:
\t\t\t\tshow_dialogue([
\t\t\t\t\t{"speaker":"ИВАН","text":"Снаружи слишком светло. Я не вижу улицу… только белый коридор."},
\t\t\t\t\t{"speaker":"HOPPER","text":"БЛАГОДАРИМ ЗА ВЕРНОСТЬ КОМПАНИИ. СЛЕДУЮЩАЯ СМЕНА НАЧИНАЕТСЯ."}
\t\t\t\t], Callable(self, "_begin_white_transition"))
\t\t\treturn
\t\tif action_id == "npc_boris":
""", 1)

# The third-night body is a story discovery, not just a prop.
s = s.replace("""\tif mode != "night":
\t\treturn
\tif action_id == "camera_console":
""", """\tif mode != "night":
\t\treturn
\tif action_id == "guard_remains":
\t\tif night_number >= 3 and not guard_remains_seen:
\t\t\tguard_remains_seen = true
\t\t\t_add_inventory_item("Отчёт охраны №04 — тело найдено в санузле")
\t\t\t_play_sfx("door_rattle")
\t\t\tshow_dialogue([
\t\t\t\t{"speaker":"ИВАН","text":"Это охранник с фотографии у входа… Его пропуск всё ещё на шее. Кто-то закрепил его здесь и оставил табличку, будто это обычная проверка."},
\t\t\t\t{"speaker":"АСЯ","text":"Его звали Михаил. Он первым заметил, что Хоппер выходит из комнаты 404 без команды. Наутро в журнале написали, что он уволился."},
\t\t\t\t{"speaker":"HOPPER","text":"СОТРУДНИК №04 НЕ ЯВИЛСЯ НА СЛЕДУЮЩУЮ СМЕНУ. ПРОСЬБА НЕ РАСПРОСТРАНЯТЬ НЕПРОВЕРЕННЫЕ СВЕДЕНИЯ."}
\t\t\t])
\t\telse:
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Я уже осмотрел место. Здесь больше нечего трогать."}])
\t\treturn
\tif action_id == "guard_report":
\t\tshow_dialogue([{"speaker":"ИВАН","text":"В отчёте написано: Михаил сообщил о голосе из комнаты 404. Запись закрыли как несчастный случай ещё до того, как его нашли."}])
\t\treturn
\tif action_id == "maintenance_log":
\t\tshow_dialogue([{"speaker":"ИВАН","text":"В журнале мастерской отмечено, что дверь санузла ремонтировали изнутри. Но заявка поступила с моего пропуска."}])
\t\treturn
\tif action_id == "camera_console":
""", 1)

# Replace the night-completion function cleanly: each 06:00 begins a walkable morning.
start = s.index("func _complete_night() -> void:")
end = s.index("func _begin_day_interlude() -> void:", start)
complete = r'''
func _complete_night() -> void:
	mode = "day"
	badge_returned = false
	_set_dawn_lighting(true)
	player.controls_locked = true
	for m in mascots:
		m.visible = false
	_save_progress()
	_set_day_npcs_active(true)
	var day_lines: Array = []
	if night_number < 6:
		next_night_number = night_number + 1
		match night_number:
			1:
				day_lines = [{"speaker":"БОРИС ГЛЫБОВ","text":"Ты снова здесь. Хорошо. Я не думал, что кто-то сможет закрыть первую смену."},{"speaker":"ИВАН","text":"В журнале есть фамилии людей, которых никогда не было в офисе. И одна из них — моя."},{"speaker":"АСЯ","text":"Я оставила тебе записи. Не доверяй Борису до конца. Он тоже подписал протокол."}]
			2:
				day_lines = [{"speaker":"БОРИС","text":"Камеры старые. Они часто показывают задержанный кадр."},{"speaker":"ИВАН","text":"На одном кадре я стою в архиве. Но в это время я был в серверной."},{"speaker":"АСЯ","text":"Задержка не объясняет вторую фигуру. Я видела её ещё до запуска маскотов."}]
			3:
				day_lines = [{"speaker":"ИВАН","text":"В архиве лежат заявления об увольнении. Все подписаны одним человеком — мной."},{"speaker":"БОРИС","text":"Компания просто сохраняет опыт сотрудников."},{"speaker":"АСЯ","text":"Они копируют человека, а потом стирают оригинал."}]
			4:
				day_lines = [{"speaker":"ИВАН","text":"Ася продолжает мне звонить, хотя её давно нет в штате."},{"speaker":"БОРИС","text":"Она знала о рисках."},{"speaker":"АСЯ","text":"Я пыталась остановить Хоппера. Борис закрыл дверь снаружи."}]
			5:
				day_lines = [{"speaker":"БОРИС","text":"Если система попросит подтверждение личности — не отвечай своим именем."},{"speaker":"ИВАН","text":"Почему?"},{"speaker":"БОРИС","text":"Потому что она уже умеет отвечать вместо тебя."},{"speaker":"АСЯ","text":"В комнате 404 исходный файл. Не оставляй Хоппера включённым."}]
	else:
		next_night_number = 7
		day_lines = [{"speaker":"ИВАН","text":"Шесть утра. Шесть смен. Теперь я понимаю, почему мой пропуск был оформлен до моего найма."},{"speaker":"АСЯ","text":"Ты нашёл исходный протокол. Теперь у тебя есть выбор: выйти и оставить копии внутри или открыть архив для всех."},{"speaker":"БОРИС","text":"Я буду у ресепшена. На этот раз я не стану закрывать дверь."}]
	show_dialogue(day_lines, Callable(self, "_begin_day_interlude"))
'''
s = s[:start] + complete + "\n" + s[end:]

s = s.replace("""func _begin_day_interlude() -> void:
\tmode = "day"
\tday_time_left = 38.0
\tplayer.controls_locked = false
\t_update_interaction_prompt()
""", """func _begin_day_interlude() -> void:
\tmode = "day"
\tday_time_left = 0.0
\tbadge_returned = false
\t_set_dawn_lighting(true)
\tif guard_remains_root != null:
\t\tguard_remains_root.visible = false
\tfor interactable in get_tree().get_nodes_in_group("interactable"):
\t\tif interactable is Node3D:
\t\t\tvar action := str(interactable.get("action_id"))
\t\t\tif action in ["badge_return", "day_exit"]:
\t\t\t\tinteractable.visible = true
\t\t\t\tinteractable.set("collision_layer", 1)
\t\t\t\tinteractable.set("collision_mask", 1)
\t\t\telif action == "guard_remains":
\t\t\t\tinteractable.visible = false
\t\t\t\tinteractable.set("collision_layer", 0)
\t\t\t\tinteractable.set("collision_mask", 0)
\tplayer.controls_locked = false
\t_update_hud()
\t_update_interaction_prompt()

func _begin_white_transition() -> void:
\tif dawn_overlay == null:
\t\t_finish_day_exit()
\t\treturn
\tmode = "transition"
\tplayer.controls_locked = true
\t_set_day_npcs_active(false)
\tvar fade_in := create_tween()
\tfade_in.tween_property(dawn_overlay, "modulate:a", 1.0, 2.0).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN)
\tfade_in.finished.connect(_finish_day_exit)

func _finish_day_exit() -> void:
\tif next_night_number <= 6:
\t\t_start_night(next_night_number)
\telse:
\t\t_finish_good_ending()
\tif dawn_overlay != null:
\t\tvar fade_out := create_tween()
\t\tfade_out.tween_property(dawn_overlay, "modulate:a", 0.0, 2.2).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
""", 1)

p.write_text(s, encoding="utf-8")
print("Expanded map, third-night discovery and manual dawn-to-night cycle applied.")
