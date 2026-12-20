from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts/game.gd"
s = path.read_text(encoding="utf-8")

if "func _build_cinematic_park() -> void:" in s:
    print("Cinematic park prologue and newspaper epilogue already applied.")
    raise SystemExit(0)

s = s.replace(
    "var secret_key_rects: Array[ColorRect] = []\n",
    """var secret_key_rects: Array[ColorRect] = []
var park_root: Node3D
var park_camera: Camera3D
var shop_camera: Camera3D
var newspaper_button: Button
var newspaper_panel: Panel
""",
    1
)

s = s.replace(
    "\t_build_environment()\n\t_build_map()",
    "\t_build_environment()\n\t_build_map()\n\t_build_cinematic_park()",
    1
)

start = s.index("func _begin_game() -> void:")
end = s.index("\nfunc _continue_game() -> void:", start)
begin = """func _begin_game() -> void:
	menu_layer.visible = false
	hud.visible = true
	player.controls_locked = true
	player.visible = false
	player.flashlight_on = false
	player.flashlight.visible = false
	player.set_flashlight_visual(false)
	clues.clear()
	completed_tasks.clear()
	guard_remains_seen = false
	badge_returned = false
	power = 100.0
	night_number = 0
	mode = "cinematic_intro"
	ending_layer.visible = false
	park_camera.current = true
	shop_camera.current = false
	clock_label.visible = false
	power_label.visible = false
	task_label.visible = false
	prompt_label.visible = false
	interact_button.visible = false
	show_dialogue([
		{"id":"park_001","speaker":"ИВАН","text":"Алло, Дим? Да, это я. Слушай, ты не знаешь, там случайно нигде охранники не нужны?"},
		{"id":"park_002","speaker":"ДИМА","text":"Опять без работы? Ты же говорил, что на прошлой неделе собеседование было."},
		{"id":"park_003","speaker":"ИВАН","text":"Было. Сказали, что перезвонят. Как и в прошлый раз. Я уже третью неделю отправляю резюме — тишина."},
		{"id":"park_004","speaker":"ДИМА","text":"Не загоняйся. Найдётся что-нибудь. Главное, не соглашайся на совсем мутные ночные смены."},
		{"id":"park_005","speaker":"ИВАН","text":"Да я уже не выбираю особо. Ладно, пойду хоть энергетик куплю. Потом наберу."},
		{"id":"park_006","speaker":"ДИМА","text":"Давай. И смотри там, береги себя."},
		{"id":"park_007","speaker":"ИВАН","text":"Ага. Давай."}
	], Callable(self, "_intro_after_phone"))

func _intro_after_phone() -> void:
	park_camera.current = false
	shop_camera.current = true
	show_dialogue([
		{"id":"park_008","speaker":"ИВАН","text":"Магазин ещё открыт. Возьму энергетик и домой."},
		{"id":"park_009","speaker":"ИВАН","text":"Подождите... На двери объявление. «Требуется ночной охранник»."},
		{"id":"park_010","speaker":"ИВАН","text":"Оплата каждую неделю, жильё не требуется, опыт не обязателен. HOPPER Inc... Странно, о такой компании я не слышал."},
		{"id":"park_011","speaker":"ИВАН","text":"Но мне нужна работа. Позвоню по номеру. Что может случиться на обычной смене охраны?"}
	], Callable(self, "_intro_accept_job"))

func _intro_accept_job() -> void:
	park_camera.current = false
	shop_camera.current = false
	player.visible = true
	clock_label.visible = true
	power_label.visible = true
	task_label.visible = true
	prompt_label.visible = true
	_start_night(1)
"""
s = s[:start] + begin + s[end:]

# Build an original, lightweight 3D park/store scene with two fixed cinematic camera angles.
insert_at = s.index("\nfunc _show_main_menu() -> void:")
park = r'''
func _park_material(color: Color, roughness := 0.9) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = roughness
	return m

func _park_box(parent: Node3D, size: Vector3, pos: Vector3, material: Material, rotation := Vector3.ZERO) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	item.mesh = mesh
	item.position = pos
	item.rotation = rotation
	item.material_override = material
	parent.add_child(item)
	return item

func _park_cylinder(parent: Node3D, radius: float, height: float, pos: Vector3, material: Material) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = height
	item.mesh = mesh
	item.position = pos
	item.material_override = material
	parent.add_child(item)
	return item

func _build_cinematic_park() -> void:
	park_root = Node3D.new()
	park_root.name = "OpeningParkAndStore"
	add_child(park_root)
	var grass := _park_material(Color("465448"))
	var pavement := _park_material(Color("77766d"))
	var concrete := _park_material(Color("77756c"))
	var wood := _park_material(Color("514337"))
	var metal := _park_material(Color("292f31"), 0.65)
	var glass := _park_material(Color("34484a"), 0.28)
	var warm := _park_material(Color("d4b77a"), 0.45)
	var dark := _park_material(Color("171c1d"))
	var paper := _park_material(Color("d8d0b8"))
	_park_box(park_root, Vector3(34, 0.25, 30), Vector3(0, -0.18, -2), grass)
	_park_box(park_root, Vector3(5.5, 0.08, 26), Vector3(1.0, -0.035, -2), pavement)
	_park_box(park_root, Vector3(9.0, 0.10, 4.8), Vector3(-6.5, -0.01, -5.2), concrete)
	# Park bench with a seated civilian silhouette.
	_park_box(park_root, Vector3(2.2, 0.13, 0.52), Vector3(0, 0.62, 0), wood)
	_park_box(park_root, Vector3(2.2, 0.14, 0.20), Vector3(0, 1.03, 0.20), wood)
	for x in [-0.82, 0.82]:
		_park_box(park_root, Vector3(0.12, 0.72, 0.12), Vector3(x, 0.34, 0), metal)
		_park_box(park_root, Vector3(0.12, 0.55, 0.12), Vector3(x, 0.84, 0.20), metal)
	var jacket := _park_material(Color("252c30"))
	var trousers := _park_material(Color("202326"))
	var skin := _park_material(Color("a98269"))
	var hair := _park_material(Color("242322"))
	_park_box(park_root, Vector3(0.66, 0.78, 0.38), Vector3(0, 1.22, 0.04), jacket, Vector3(-0.12, 0, 0))
	var head := MeshInstance3D.new()
	var head_mesh := SphereMesh.new()
	head_mesh.radius = 0.19
	head_mesh.height = 0.38
	head.mesh = head_mesh
	head.position = Vector3(0.02, 1.78, -0.02)
	head.material_override = skin
	park_root.add_child(head)
	var hair_mesh := MeshInstance3D.new()
	var hair_shape := SphereMesh.new()
	hair_shape.radius = 0.195
	hair_shape.height = 0.20
	hair_mesh.mesh = hair_shape
	hair_mesh.position = Vector3(0.02, 1.91, -0.02)
	hair_mesh.material_override = hair
	park_root.add_child(hair_mesh)
	for side in [-1.0, 1.0]:
		_park_box(park_root, Vector3(0.24, 0.68, 0.28), Vector3(side * 0.22, 0.53, -0.26), trousers, Vector3(-0.22, 0, side * -0.05))
	_park_box(park_root, Vector3(0.12, 0.24, 0.10), Vector3(0.37, 1.44, -0.10), skin, Vector3(0, 0, -0.5))
	# Phone held beside the ear.
	_park_box(park_root, Vector3(0.045, 0.12, 0.018), Vector3(0.39, 1.56, -0.14), dark, Vector3(0, 0, -0.15))
	# Trees, low hedges and a warm street lamp.
	for tree_pos in [Vector3(-5, 0, 2), Vector3(5, 0, 1), Vector3(8, 0, -7), Vector3(-9, 0, 4)]:
		_park_cylinder(park_root, 0.20, 2.8, tree_pos + Vector3(0, 1.35, 0), wood)
		var crown := MeshInstance3D.new()
		var crown_mesh := SphereMesh.new()
		crown_mesh.radius = 1.05
		crown_mesh.height = 1.9
		crown.mesh = crown_mesh
		crown.position = tree_pos + Vector3(0, 3.0, 0)
		crown.material_override = grass
		park_root.add_child(crown)
	for x in [-3.6, 3.6]:
		_park_box(park_root, Vector3(1.4, 0.55, 0.6), Vector3(x, 0.27, -2.0), grass)
	_park_cylinder(park_root, 0.07, 4.2, Vector3(4.5, 2.1, -3.4), metal)
	_park_box(park_root, Vector3(0.52, 0.12, 0.30), Vector3(4.5, 4.2, -3.4), warm)
	var lamp := OmniLight3D.new()
	lamp.position = Vector3(4.5, 4.0, -3.4)
	lamp.light_color = Color("e6c58e")
	lamp.light_energy = 0.75
	lamp.omni_range = 9.0
	lamp.shadow_enabled = false
	park_root.add_child(lamp)
	# Convenience store frontage.
	_park_box(park_root, Vector3(8.0, 4.3, 0.45), Vector3(-7.0, 2.05, -7.0), concrete)
	_park_box(park_root, Vector3(2.6, 2.25, 0.08), Vector3(-8.1, 1.55, -6.73), glass)
	_park_box(park_root, Vector3(1.35, 2.25, 0.09), Vector3(-5.65, 1.55, -6.72), dark)
	_park_box(park_root, Vector3(7.5, 0.48, 0.20), Vector3(-7.0, 4.25, -6.72), dark)
	var shop_name := Label3D.new()
	shop_name.text = "ПРОДУКТЫ  •  24 ЧАСА"
	shop_name.position = Vector3(-7.0, 4.28, -6.55)
	shop_name.font_size = 34
	shop_name.modulate = Color("e4c995")
	shop_name.outline_size = 5
	shop_name.outline_modulate = Color("111617")
	shop_name.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	park_root.add_child(shop_name)
	# The job notice is a physical paper sheet on the shop door.
	_park_box(park_root, Vector3(0.82, 1.15, 0.055), Vector3(-5.65, 1.65, -6.60), paper)
	var notice := Label3D.new()
	notice.text = "ТРЕБУЕТСЯ\nНОЧНОЙ ОХРАННИК\n\nHOPPER INC.\nОПЫТ НЕ ОБЯЗАТЕЛЕН\n\nТЕЛ. 8-800-404"
	notice.position = Vector3(-5.65, 1.68, -6.54)
	notice.font_size = 25
	notice.modulate = Color("292721")
	notice.outline_size = 0
	notice.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	park_root.add_child(notice)
	# A subdued, dusk-like light setup for the opening.
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-24, -32, 0)
	sun.light_color = Color("b9a78d")
	sun.light_energy = 0.55
	sun.shadow_enabled = true
	park_root.add_child(sun)
	park_camera = Camera3D.new()
	park_camera.position = Vector3(3.8, 2.35, 5.2)
	park_root.add_child(park_camera)
	park_camera.look_at(Vector3(0, 1.18, 0), Vector3.UP)
	shop_camera = Camera3D.new()
	shop_camera.position = Vector3(-3.4, 2.05, 2.3)
	park_root.add_child(shop_camera)
	shop_camera.look_at(Vector3(-6.2, 1.55, -6.6), Vector3.UP)
	park_camera.current = false
	shop_camera.current = false

'''
s = s[:insert_at] + "\n" + park + s[insert_at:]

# Add newspaper UI elements to the ending layer.
anchor = '\tvar restart := _button(ending_layer, "В ГЛАВНОЕ МЕНЮ", Vector2(490, 510), Vector2(300, 58))\n\trestart.pressed.connect(_return_to_menu)\n\tending_layer.visible = false'
replacement = '''	newspaper_panel = Panel.new()
	newspaper_panel.position = Vector2(205, 62)
	newspaper_panel.size = Vector2(870, 550)
	var news_style := StyleBoxFlat.new()
	news_style.bg_color = Color("d8d0b8")
	news_style.border_color = Color("817a69")
	news_style.set_border_width_all(3)
	news_style.content_margin_left = 28
	news_style.content_margin_right = 28
	news_style.content_margin_top = 18
	news_style.content_margin_bottom = 18
	newspaper_panel.add_theme_stylebox_override("panel", news_style)
	ending_layer.add_child(newspaper_panel)
	var paper_masthead := _label(newspaper_panel, "HOPPER DAILY     •     ГОРОДСКИЕ НОВОСТИ     •     СПЕЦВЫПУСК", Vector2(10, 8), Vector2(790, 35), 17, Color("252722"))
	paper_masthead.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var paper_rule := ColorRect.new()
	paper_rule.position = Vector2(12, 49)
	paper_rule.size = Vector2(790, 3)
	paper_rule.color = Color("393a33")
	newspaper_panel.add_child(paper_rule)
	var paper_headline := _label(newspaper_panel, "HOPPER INC. ПОБЕЖДЁН.\nВ ЗДАНИИ ОБНАРУЖЕНЫ ПРОБЛЕМЫ С ПРОВОДКОЙ", Vector2(20, 68), Vector2(770, 100), 27, Color("252722"))
	paper_headline.name = "NewspaperHeadline"
	paper_headline.add_theme_font_size_override("font_size", 27)
	paper_headline.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var paper_photo := ColorRect.new()
	paper_photo.position = Vector2(24, 184)
	paper_photo.size = Vector2(300, 150)
	paper_photo.color = Color("343a38")
	newspaper_panel.add_child(paper_photo)
	var photo_building := ColorRect.new()
	photo_building.position = Vector2(70, 60)
	photo_building.size = Vector2(160, 90)
	photo_building.color = Color("161a1a")
	paper_photo.add_child(photo_building)
	var photo_fire := ColorRect.new()
	photo_fire.position = Vector2(98, 36)
	photo_fire.size = Vector2(28, 54)
	photo_fire.color = Color("8c5137")
	paper_photo.add_child(photo_fire)
	var photo_caption := _label(newspaper_panel, "Здание HOPPER INC. после пожара", Vector2(24, 340), Vector2(300, 30), 13, Color("44443b"))
	photo_caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	var paper_article := _label(newspaper_panel, "После исчезновения системы HOPPER и освобождения сотрудников независимая комиссия обследовала комплекс компании.\n\nИнженеры обнаружили серьёзные нарушения изоляции и повреждения электропроводки. Проверка должна была продолжиться на следующий день.\n\nОднако следующей ночью в здании вспыхнул пожар. Огонь быстро распространился по этажам, и к утру от комплекса остался лишь обгоревший каркас.\n\nПричины возгорания официально расследуются. Представители компании от комментариев отказались.", Vector2(350, 184), Vector2(465, 320), 17, Color("292a25"))
	paper_article.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	var paper_date := _label(newspaper_panel, "АРХИВНЫЙ ВЫПУСК  •  ПОЖАР ПРОИЗОШЁЛ СЛЕДУЮЩЕЙ НОЧЬЮ", Vector2(20, 505), Vector2(780, 25), 13, Color("565448"))
	paper_date.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	newspaper_panel.visible = false
	newspaper_button = _button(ending_layer, "ЧИТАТЬ ГАЗЕТУ", Vector2(490, 510), Vector2(300, 58))
	newspaper_button.pressed.connect(_show_newspaper_epilogue)
	newspaper_button.visible = false
	var restart := _button(ending_layer, "В ГЛАВНОЕ МЕНЮ", Vector2(490, 510), Vector2(300, 58))
	restart.pressed.connect(_return_to_menu)
	restart.name = "EndingRestart"
	ending_layer.visible = false'''
if anchor not in s:
    raise SystemExit("Ending UI anchor not found")
s = s.replace(anchor, replacement, 1)

# Insert epilogue presenter.
anchor = "\nfunc _start_secret_level() -> void:"
epilogue = '''
func _show_newspaper_epilogue() -> void:
	ending_layer.get_node("EndingHeading").visible = false
	ending_layer.get_node("EndingBody").visible = false
	newspaper_button.visible = false
	newspaper_panel.visible = true
	ending_layer.get_node("EndingRestart").position = Vector2(490, 625)
	ending_layer.get_node("EndingRestart").visible = true

'''
if anchor not in s:
    raise SystemExit("Secret level anchor not found")
s = s.replace(anchor, "\n" + epilogue + anchor, 1)

# Make the post-Hopper victory lead into the newspaper rather than immediately back to menu.
old = '''func _finish_good_ending() -> void:
	_save_progress()
	_show_ending("ЭВАКУАЦИЯ", "Лифт открылся. На первом этаже не было ни охраны, ни сотрудников. Только табличка с надписью: «HOPPER Inc. — мы помним каждого».\\n\\nИван вышел на улицу. В кармане остался пропуск с номером 404.", true, "end_001")
'''
new = '''func _finish_good_ending() -> void:
	_save_progress()
	newspaper_panel.visible = false
	newspaper_button.visible = true
	ending_layer.get_node("EndingRestart").visible = false
	_show_ending("ПОБЕДА НАД ХОППЕРОМ", "Лифт открылся. Иван выбрался из здания, а система HOPPER прекратила работу.\\n\\nКазалось, всё закончилось. Но на следующий день городские газеты сообщили новые подробности.", true, "end_001")
'''
if old not in s:
    raise SystemExit("Good ending function anchor not found")
s = s.replace(old, new, 1)

# Ensure all menu returns and fresh night starts restore the playable camera and HUD.
s = s.replace('''func _start_night(number: int, restore: bool = false) -> void:
	night_number = number
''','''func _start_night(number: int, restore: bool = false) -> void:
	player.camera.current = true
	player.visible = true
	park_camera.current = false
	shop_camera.current = false
	clock_label.visible = true
	power_label.visible = true
	task_label.visible = true
	prompt_label.visible = true
	night_number = number
''',1)
s = s.replace('''	ending_layer.visible = false
	death_layer.visible = false
''','''	ending_layer.visible = false
	newspaper_panel.visible = false
	newspaper_button.visible = false
	death_layer.visible = false
''',1)

path.write_text(s, encoding="utf-8")
print("Added cinematic park/phone/store job-offer prologue and newspaper/fire epilogue after defeating HOPPER.")
