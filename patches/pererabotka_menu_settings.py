from pathlib import Path
import sys
root = Path(sys.argv[1])
p = root / "scripts/game.gd"
s = p.read_text(encoding="utf-8")
if "var menu_villain: HorrorMascot" in s:
    print("Menu/settings patch already applied.")
    raise SystemExit(0)
s = s.replace("var menu_layer: Control\n", "var menu_layer: Control\nvar menu_villain: HorrorMascot\nvar menu_camera: Camera3D\nvar settings_panel: Control\nvar graphics_quality := 1\nvar target_fps := 60\nvar master_volume := 0.8\nvar sensitivity_scale := 1.0\n", 1)
a = s.index("func _build_menu(layer: CanvasLayer) -> void:")
b = s.index("\nfunc _build_camera_layer(layer: CanvasLayer) -> void:", a)
menu = r'''func _build_menu(layer: CanvasLayer) -> void:
	menu_layer = Control.new()
	menu_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	layer.add_child(menu_layer)
	var stage := Node3D.new()
	stage.position = Vector3(24, 0, 0)
	add_child(stage)
	menu_camera = Camera3D.new()
	menu_camera.position = Vector3(2.8, 2.15, 7.4)
	menu_camera.fov = 48.0
	stage.add_child(menu_camera)
	menu_camera.look_at(Vector3(0, 1.25, 0), Vector3.UP)
	menu_camera.current = true
	_box_mesh(stage, Vector3(14, 0.18, 9), Vector3(0, -0.12, -1), _mat(Color("242522"), 0.72, 0.18), false)
	_box_mesh(stage, Vector3(12, 6, 0.25), Vector3(0, 2.7, -3.2), _mat(Color("111719")), false)
	var key_light := OmniLight3D.new()
	key_light.position = Vector3(1, 4.2, 2.2)
	key_light.light_color = Color("d5c4a2")
	key_light.light_energy = 1.25
	key_light.omni_range = 10
	stage.add_child(key_light)
	var red_light := OmniLight3D.new()
	red_light.position = Vector3(-3.2, 2.8, -1.8)
	red_light.light_color = Color("8a3430")
	red_light.light_energy = 1.8
	red_light.omni_range = 6
	stage.add_child(red_light)
	var villain_node := CharacterBody3D.new()
	villain_node.set_script(MascotScript)
	menu_villain = villain_node as HorrorMascot
	menu_villain.mascot_id = "Hopper"
	menu_villain.display_name = "ХОППЕР"
	menu_villain.body_color = Color("c3b69a")
	menu_villain.accent_color = Color("171a1b")
	menu_villain.active_nights.clear()
	menu_villain.position = Vector3(0.9, 0, -0.35)
	menu_villain.scale = Vector3(1.28, 1.28, 1.28)
	stage.add_child(menu_villain)
	var shade := ColorRect.new()
	shade.color = Color(0.012, 0.018, 0.021, 0.74)
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	menu_layer.add_child(shade)
	var panel := Panel.new()
	panel.position = Vector2(34, 48)
	panel.size = Vector2(530, 620)
	panel.add_theme_stylebox_override("panel", _button_style(Color(0.025, 0.035, 0.04, 0.84)))
	menu_layer.add_child(panel)
	_label(panel, "П Е Р Е Р А Б О Т К А", Vector2(30, 42), Vector2(470, 72), 36, Color("ded7c3"))
	_label(panel, "HOPPER Inc.  /  13-Й ЭТАЖ  /  2019", Vector2(32, 116), Vector2(460, 30), 15, Color("9f8b70"))
	var warning := _label(panel, "СМЕНА НАЧИНАЕТСЯ ПОСЛЕ ЗАКРЫТИЯ ОФИСА.", Vector2(32, 166), Vector2(460, 48), 14, Color("9ba39c"))
	warning.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var start := _button(panel, "НАЧАТЬ РАБОТУ", Vector2(32, 258), Vector2(450, 58))
	start.pressed.connect(_begin_game)
	var resume := _button(panel, "ПРОДОЛЖИТЬ", Vector2(32, 330), Vector2(450, 52))
	resume.pressed.connect(_continue_game)
	var settings := _button(panel, "НАСТРОЙКИ", Vector2(32, 396), Vector2(450, 52))
	settings.pressed.connect(func(): settings_panel.visible = true)
	var quit := _button(panel, "ВЫХОД", Vector2(32, 462), Vector2(450, 48))
	quit.pressed.connect(func(): get_tree().quit())
	_label(panel, "WASD — ДВИЖЕНИЕ  •  МЫШЬ / СЕНСОР — ОБЗОР", Vector2(32, 555), Vector2(465, 28), 12, Color("78817d"))
	settings_panel = Panel.new()
	settings_panel.position = Vector2(260, 74)
	settings_panel.size = Vector2(760, 570)
	settings_panel.add_theme_stylebox_override("panel", _button_style(Color(0.025, 0.035, 0.04, 0.98)))
	menu_layer.add_child(settings_panel)
	_label(settings_panel, "НАСТРОЙКИ", Vector2(34, 22), Vector2(680, 48), 30, Color("ded7c3"))
	_label(settings_panel, "КАЧЕСТВО ГРАФИКИ", Vector2(38, 92), Vector2(250, 28), 17, Color("c4a477"))
	var quality := OptionButton.new()
	quality.position = Vector2(300, 84)
	quality.size = Vector2(400, 42)
	quality.add_item("НИЗКОЕ — БОЛЬШЕ FPS", 0)
	quality.add_item("СРЕДНЕЕ — БАЛАНС", 1)
	quality.add_item("ВЫСОКОЕ — ДЕТАЛИ", 2)
	quality.select(graphics_quality)
	quality.item_selected.connect(_apply_graphics)
	settings_panel.add_child(quality)
	_label(settings_panel, "ОГРАНИЧЕНИЕ FPS", Vector2(38, 158), Vector2(250, 28), 17, Color("c4a477"))
	var fps := OptionButton.new()
	fps.position = Vector2(300, 150)
	fps.size = Vector2(400, 42)
	fps.add_item("30 FPS", 30)
	fps.add_item("60 FPS", 60)
	fps.add_item("90 FPS", 90)
	fps.select(1 if target_fps == 60 else (2 if target_fps == 90 else 0))
	fps.item_selected.connect(func(i: int):
		target_fps = [30, 60, 90][i]
		Engine.max_fps = target_fps
		_save_game_settings()
	)
	settings_panel.add_child(fps)
	_label(settings_panel, "ЧУВСТВИТЕЛЬНОСТЬ ОБЗОРА", Vector2(38, 230), Vector2(270, 28), 17, Color("c4a477"))
	var sens := HSlider.new()
	sens.position = Vector2(300, 226)
	sens.size = Vector2(340, 34)
	sens.min_value = 0.5
	sens.max_value = 2.5
	sens.step = 0.1
	sens.value = sensitivity_scale
	sens.value_changed.connect(func(v: float):
		sensitivity_scale = v
		player.mouse_sensitivity = 0.0022 * v
		_save_game_settings()
	)
	settings_panel.add_child(sens)
	_label(settings_panel, "ГРОМКОСТЬ", Vector2(38, 300), Vector2(220, 28), 17, Color("c4a477"))
	var vol := HSlider.new()
	vol.position = Vector2(300, 296)
	vol.size = Vector2(340, 34)
	vol.min_value = 0
	vol.max_value = 1
	vol.step = 0.05
	vol.value = master_volume
	vol.value_changed.connect(func(v: float):
		master_volume = v
		AudioServer.set_bus_volume_db(0, linear_to_db(maxf(v, 0.001)))
		_save_game_settings()
	)
	settings_panel.add_child(vol)
	var help := _label(settings_panel, "WASD / экранные кнопки — движение; свайп — обзор; E — действие; F — фонарь.", Vector2(38, 366), Vector2(675, 48), 13, Color("8e9992"))
	help.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var back := _button(settings_panel, "НАЗАД", Vector2(38, 468), Vector2(300, 54))
	back.pressed.connect(func(): settings_panel.visible = false)
	var reset := _button(settings_panel, "ПО УМОЛЧАНИЮ", Vector2(360, 468), Vector2(340, 54))
	reset.pressed.connect(_reset_game_settings)
	settings_panel.visible = false
	_load_game_settings()

func _load_game_settings() -> void:
	var cfg := ConfigFile.new()
	if cfg.load("user://pererabotka_settings.cfg") == OK:
		graphics_quality = int(cfg.get_value("video", "quality", 1))
		target_fps = int(cfg.get_value("video", "fps", 60))
		sensitivity_scale = float(cfg.get_value("controls", "sensitivity", 1.0))
		master_volume = float(cfg.get_value("audio", "volume", 0.8))
	player.mouse_sensitivity = 0.0022 * sensitivity_scale
	Engine.max_fps = target_fps
	AudioServer.set_bus_volume_db(0, linear_to_db(maxf(master_volume, 0.001)))
	_apply_graphics(graphics_quality)

func _save_game_settings() -> void:
	var cfg := ConfigFile.new()
	cfg.set_value("video", "quality", graphics_quality)
	cfg.set_value("video", "fps", target_fps)
	cfg.set_value("controls", "sensitivity", sensitivity_scale)
	cfg.set_value("audio", "volume", master_volume)
	cfg.save("user://pererabotka_settings.cfg")

func _apply_graphics(index: int) -> void:
	graphics_quality = clampi(index, 0, 2)
	if environment != null and environment.environment != null:
		environment.environment.fog_enabled = graphics_quality >= 1
		environment.environment.ambient_light_energy = [0.28, 0.22, 0.25][graphics_quality]
	for light in flicker_lights:
		if is_instance_valid(light):
			light.light_energy = [0.30, 0.38, 0.46][graphics_quality]
	_save_game_settings()

func _reset_game_settings() -> void:
	graphics_quality = 1
	target_fps = 60
	sensitivity_scale = 1.0
	master_volume = 0.8
	player.mouse_sensitivity = 0.0022
	Engine.max_fps = 60
	AudioServer.set_bus_volume_db(0, linear_to_db(master_volume))
	_apply_graphics(graphics_quality)
	_save_game_settings()
'''
s = s[:a] + menu + s[b:]
s = s.replace('func _show_main_menu() -> void:\n\tmode = "menu"', 'func _show_main_menu() -> void:\n\tmode = "menu"\n\tif menu_camera != null:\n\t\tmenu_camera.current = true', 1)
s = s.replace('func _return_to_menu() -> void:\n\tmode = "menu"', 'func _return_to_menu() -> void:\n\tmode = "menu"\n\tif menu_camera != null:\n\t\tmenu_camera.current = true', 1)
s = s.replace('func _begin_game() -> void:\n\tmenu_layer.visible = false', 'func _begin_game() -> void:\n\tmenu_layer.visible = false\n\tplayer.camera.current = true', 1)
s = s.replace('func _continue_game() -> void:\n\tmenu_layer.visible = false', 'func _continue_game() -> void:\n\tmenu_layer.visible = false\n\tplayer.camera.current = true', 1)
p.write_text(s, encoding="utf-8")
print("Added animated Hopper menu and persistent graphics, FPS, sensitivity and audio settings.")
