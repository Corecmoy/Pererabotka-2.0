extends Node2D

const ROOM_NAMES := [
	"ВЕСТИБЮЛЬ", "РЕСЕПШЕН", "ОФИС ОХРАНЫ", "КОРИДОР А", 
	"АРХИВ", "КОМНАТА ПЕРСОНАЛА", "СТОЛОВАЯ", "ТУАЛЕТ",
	"МАСТЕРСКАЯ", "СКЛАД", "ГЕНЕРАТОРНАЯ", "КОРИДОР Б",
	"ЗАЛ МАСКОТОВ", "СЦЕНА", "ЗАКУЛИСЬЕ", "ПАРК"
]
const ROOM_LINKS := [
	[1, 3], [0, 2, 4], [1, 3], [0, 2, 4, 5],
	[1, 3, 6], [3, 6, 7], [4, 5, 8], [5, 9],
	[6, 9, 10], [7, 8, 11], [8, 11], [9, 10, 12, 14],
	[11, 13, 14], [12, 14], [11, 12, 15], [14]
]
const ROOM_COLORS := [
	Color("#25282b"), Color("#34302b"), Color("#20272a"), Color("#292b2d"),
	Color("#34302a"), Color("#302c29"), Color("#34302c"), Color("#292b2a"),
	Color("#34302b"), Color("#292b2b"), Color("#272a28"), Color("#25282b"),
	Color("#302a27"), Color("#352c29"), Color("#27292a"), Color("#26302b")
]

var current_room := 0
var night := 1
var shift_minutes := 0.0
var fatigue := 100.0
var sanity := 100.0
var power := 100.0
var flashlight := false
var tablet_open := false
var camera_mode := false
var hiding := false
var task_done := false
var task_text := "ПРОВЕРИТЬ ЖУРНАЛ ПОСЕТИТЕЛЕЙ"
var dialogue := "Смена начинается. Осмотрись и проверь журнал."
var show_map := false
var mascot_room := -1
var mascot_clock := 0.0
var elapsed := 0.0
var message_timer := 5.0
var ui: CanvasLayer
var status_label: Label
var room_label: Label
var dialogue_label: Label
var watch_label: Label
var action_button: Button
var room_buttons: Array[Button] = []

func _ready() -> void:
	_build_ui()
	_update_ui()
	queue_redraw()

func _process(delta: float) -> void:
	elapsed += delta
	message_timer = maxf(0.0, message_timer - delta)
	if night >= 1:
		shift_minutes += delta * 0.9
		fatigue = maxf(0.0, fatigue - delta * 0.035)
		sanity = maxf(0.0, sanity - delta * (0.012 if not hiding else 0.002))
		if flashlight:
			power = maxf(0.0, power - delta * 0.22)
	mascot_clock += delta
	if mascot_clock > 26.0 and night >= 2:
		mascot_clock = 0.0
		mascot_room = (mascot_room + 3) % 15
		if mascot_room == current_room and not hiding:
			sanity = maxf(0.0, sanity - 14.0)
			_set_message("СЛЫШНЫ ШАГИ. НЕМЕДЛЕННО СПРЯЧЬСЯ.")
	if fatigue <= 0.0:
		_set_message("Ты слишком устал. Передохни в комнате персонала.")
	if sanity <= 0.0:
		_set_message("Паника мешает сосредоточиться. Найди безопасное место.")
	if shift_minutes >= 360.0:
		night += 1
		shift_minutes = 0.0
		mascot_room = -1
		_set_message("СМЕНА ЗАВЕРШЕНА. НАЧИНАЕТСЯ НОВАЯ НОЧЬ.")
	_update_ui()
	queue_redraw()

func _build_ui() -> void:
	ui = CanvasLayer.new()
	add_child(ui)
	var panel := Panel.new()
	panel.position = Vector2(8, 8)
	panel.size = Vector2(624, 42)
	ui.add_child(panel)
	status_label = _label(panel, "", Vector2(10, 5), Vector2(604, 30), 14)
	room_label = _label(ui, "", Vector2(18, 58), Vector2(300, 24), 17)
	watch_label = _label(ui, "", Vector2(500, 58), Vector2(120, 24), 15)
	dialogue_label = _label(ui, "", Vector2(18, 292), Vector2(604, 26), 13)
	var bottom := HBoxContainer.new()
	bottom.position = Vector2(12, 326)
	bottom.size = Vector2(616, 28)
	ui.add_child(bottom)
	_add_button(bottom, "ФОНАРЬ", _toggle_flashlight)
	_add_button(bottom, "ПЛАН", _toggle_map)
	_add_button(bottom, "КАМЕРЫ", _toggle_camera)
	_add_button(bottom, "СПРЯТАТЬСЯ", _toggle_hide)
	_add_button(bottom, "ДЕЙСТВИЕ", _interact)
	_build_map_panel()

func _label(parent: Control, value: String, pos: Vector2, size: Vector2, font_size: int) -> Label:
	var label := Label.new()
	label.text = value
	label.position = pos
	label.size = size
	label.add_theme_font_size_override("font_size", font_size)
	label.add_theme_color_override("font_color", Color("#e5dfce"))
	parent.add_child(label)
	return label

func _add_button(parent: Control, text_value: String, callback: Callable) -> void:
	var button := Button.new()
	button.text = text_value
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.add_theme_font_size_override("font_size", 11)
	button.pressed.connect(callback)
	parent.add_child(button)

func _build_map_panel() -> void:
	var map_panel := Panel.new()
	map_panel.name = "MapPanel"
	map_panel.position = Vector2(140, 88)
	map_panel.size = Vector2(360, 190)
	map_panel.visible = false
	ui.add_child(map_panel)
	_label(map_panel, "КАРТА ОБЪЕКТА — ВЫБЕРИ СОСЕДНЕЕ ПОМЕЩЕНИЕ", Vector2(10, 8), Vector2(340, 24), 12)
	var grid := GridContainer.new()
	grid.columns = 4
	grid.position = Vector2(10, 38)
	grid.size = Vector2(340, 140)
	map_panel.add_child(grid)
	for i in range(ROOM_NAMES.size()):
		var b := Button.new()
		b.text = "%02d %s" % [i + 1, ROOM_NAMES[i]]
		b.custom_minimum_size = Vector2(80, 31)
		b.add_theme_font_size_override("font_size", 8)
		b.pressed.connect(_travel_to.bind(i))
		grid.add_child(b)

func _update_ui() -> void:
	if not is_instance_valid(status_label):
		return
	status_label.text = "НОЧЬ %d   УСТАЛОСТЬ %d%%   ПСИХИКА %d%%   ПИТАНИЕ %d%%" % [night, int(fatigue), int(sanity), int(power)]
	room_label.text = ROOM_NAMES[current_room]
	watch_label.text = "%02d:%02d" % [int(shift_minutes / 60.0) + 0, int(fmod(shift_minutes, 60.0))]
	dialogue_label.text = dialogue
	var map_panel: Control = ui.get_node("MapPanel")
	map_panel.visible = tablet_open
	var buttons := get_tree().get_nodes_in_group("unused")
	if action_button:
		action_button.disabled = false

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, Vector2(640, 360)), Color("#111316"))
	draw_rect(Rect2(0, 78, 640, 206), ROOM_COLORS[current_room])
	# Hand-built pixel-art room silhouette, deliberately low-resolution geometry.
	for x in range(0, 640, 32):
		draw_line(Vector2(x, 78), Vector2(x, 284), Color("#414345"), 1.0)
	for y in range(80, 285, 32):
		draw_line(Vector2(0, y), Vector2(640, y), Color("#303235"), 1.0)
	draw_rect(Rect2(28, 132, 112, 90), Color("#191b1d"))
	draw_rect(Rect2(34, 138, 100, 78), Color("#49443a"))
	draw_rect(Rect2(42, 146, 84, 5), Color("#77705c"))
	draw_rect(Rect2(42, 160, 84, 4), Color("#77705c"))
	draw_rect(Rect2(42, 174, 84, 4), Color("#77705c"))
	draw_rect(Rect2(450, 122, 150, 100), Color("#17191b"))
	draw_rect(Rect2(458, 130, 134, 84), Color("#393b3b"))
	draw_rect(Rect2(470, 144, 110, 56), Color("#111c20"))
	draw_rect(Rect2(482, 154, 86, 4), Color("#62706b"))
	draw_rect(Rect2(482, 166, 64, 4), Color("#62706b"))
	draw_rect(Rect2(0, 268, 640, 16), Color("#17191b"))
	draw_rect(Rect2(0, 78, 640, 5), Color("#77705c"))
	# Room-specific set dressing and light flicker.
	if current_room == 10:
		for i in range(4):
			draw_rect(Rect2(210 + i * 48, 132, 26, 48), Color("#65513c"))
			draw_rect(Rect2(214 + i * 48, 140, 18, 8), Color("#b17a42"))
	elif current_room == 7:
		draw_rect(Rect2(255, 112, 110, 140), Color("#d0c8b3"))
		draw_rect(Rect2(265, 122, 90, 130), Color("#282a2b"))
	elif current_room == 13:
		draw_rect(Rect2(200, 104, 240, 14), Color("#7d3430"))
		for i in range(5):
			draw_rect(Rect2(220 + i * 42, 130, 24, 64), Color("#55453a"))
	if flashlight and power > 0:
		draw_circle(Vector2(320, 180), 110, Color(0.8, 0.75, 0.55, 0.055))
	if mascot_room == current_room:
		_draw_mascot(Vector2(320, 210))
	if hiding:
		draw_rect(Rect2(0, 78, 640, 206), Color(0.01, 0.01, 0.01, 0.82))
		draw_string(ThemeDB.fallback_font, Vector2(250, 190), "ТЫ ПРЯЧЕШЬСЯ", HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color("#c8c0aa"))
	if camera_mode:
		draw_rect(Rect2(8, 80, 624, 202), Color(0.02, 0.12, 0.10, 0.18), false, 3)
		draw_string(ThemeDB.fallback_font, Vector2(24, 106), "CCTV // LIVE FEED // " + ROOM_NAMES[current_room], HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color("#80b49b"))

func _draw_mascot(pos: Vector2) -> void:
	# Original rabbit-costume silhouette; no borrowed character artwork.
	draw_rect(Rect2(pos.x - 23, pos.y - 72, 46, 58), Color("#51453b"))
	draw_rect(Rect2(pos.x - 20, pos.y - 112, 13, 42), Color("#51453b"))
	draw_rect(Rect2(pos.x + 7, pos.y - 112, 13, 42), Color("#51453b"))
	draw_rect(Rect2(pos.x - 15, pos.y - 55, 30, 18), Color("#a88e70"))
	draw_rect(Rect2(pos.x - 12, pos.y - 42, 9, 5), Color("#d4c3a2"))
	draw_rect(Rect2(pos.x + 4, pos.y - 42, 9, 5), Color("#d4c3a2"))
	draw_rect(Rect2(pos.x - 14, pos.y - 12, 10, 34), Color("#282725"))
	draw_rect(Rect2(pos.x + 4, pos.y - 12, 10, 34), Color("#282725"))

func _set_message(value: String) -> void:
	dialogue = value
	message_timer = 5.0

func _toggle_flashlight() -> void:
	if power <= 0:
		_set_message("БАТАРЕЯ ФОНАРЯ РАЗРЯЖЕНА.")
		return
	flashlight = not flashlight
	_set_message("ФОНАРЬ ВКЛЮЧЁН." if flashlight else "ФОНАРЬ ВЫКЛЮЧЕН.")
	queue_redraw()

func _toggle_map() -> void:
	tablet_open = not tablet_open
	queue_redraw()

func _toggle_camera() -> void:
	camera_mode = not camera_mode
	_set_message("РЕЖИМ КАМЕР НА ПЛАНШЕТЕ." if camera_mode else "КАМЕРЫ ЗАКРЫТЫ.")
	queue_redraw()

func _toggle_hide() -> void:
	if current_room in [2, 5, 7, 9, 14]:
		hiding = not hiding
		_set_message("Ты спрятался." if hiding else "Ты вышел из укрытия.")
	else:
		_set_message("Здесь нет подходящего укрытия.")
	queue_redraw()

func _interact() -> void:
	if hiding:
		hiding = false
		_set_message("Ты вышел из укрытия.")
	elif current_room == 10:
		power = minf(100.0, power + 18.0)
		fatigue = minf(100.0, fatigue + 8.0)
		_set_message("ГЕНЕРАТОР ОБСЛУЖЕН. ПИТАНИЕ ВОССТАНОВЛЕНО.")
	elif current_room == 5:
		fatigue = minf(100.0, fatigue + 25.0)
		sanity = minf(100.0, sanity + 12.0)
		_set_message("Ты немного передохнул.")
	elif not task_done:
		task_done = true
		_set_message("ЗАДАЧА ВЫПОЛНЕНА: " + task_text)
	else:
		_set_message("ЗДЕСЬ ПОКА НЕТ ДОСТУПНЫХ ДЕЙСТВИЙ.")
	queue_redraw()

func _travel_to(index: int) -> void:
	if index == current_room:
		return
	if index not in ROOM_LINKS[current_room]:
		_set_message("МАРШРУТ НЕДОСТУПЕН. ИДИ ЧЕРЕЗ СОСЕДНЕЕ ПОМЕЩЕНИЕ.")
		return
	current_room = index
	tablet_open = false
	hiding = false
	_set_message("ПЕРЕХОД: " + ROOM_NAMES[current_room])
	queue_redraw()

func _input(event: InputEvent) -> void:
	if event.is_action_pressed("move_left"):
		_travel_to(ROOM_LINKS[current_room][0])
	elif event.is_action_pressed("move_right"):
		var links: Array = ROOM_LINKS[current_room]
		_travel_to(links[mini(1, links.size() - 1)])
	elif event.is_action_pressed("interact"):
		_interact()
