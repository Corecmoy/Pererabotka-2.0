#!/usr/bin/env python3
"""Add six functional hideable staff lockers and mascot locker-search behavior."""
from pathlib import Path
import sys


def once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)


def apply(root):
    gp, pp, mp = (root / "scripts" / name for name in ("game.gd", "player.gd", "mascot.gd"))
    if not all(p.exists() for p in (gp, pp, mp)):
        raise SystemExit("Required game/player/mascot scripts are missing.")
    game, player, mascot = (p.read_text(encoding="utf-8") for p in (gp, pp, mp))
    if "FUNCTIONAL_LOCKERS_V1" in game:
        print("Functional lockers already applied.")
        return

    old = '''\tfor z in [-8.7, -6.5, -4.3, 4.3, 6.5, 8.7]:
\t\t_box_mesh(self, Vector3(0.78, 1.95, 1.72), Vector3(26.9, 1.0, z), steel)
\t\tfor y in [0.55, 0.78, 1.0, 1.22, 1.44]:
\t\t\t_box_mesh(self, Vector3(0.025, 0.025, 0.78), Vector3(26.48, y, z), blue, false)
\t\t_box_mesh(self, Vector3(0.035, 0.12, 0.08), Vector3(26.43, 1.0, z + 0.55), brass, false)
'''
    new = '''\tvar locker_index := 0
\tfor z in [-8.7, -6.5, -4.3, 4.3, 6.5, 8.7]:
\t\t_add_hide_locker(z, locker_index, steel, blue, brass)
\t\tlocker_index += 1
'''
    game = once(game, old, new, "locker row")

    helper = '''
func _add_hide_locker(z: float, index: int, steel: Material, blue: Material, brass: Material) -> void:
\t# FUNCTIONAL_LOCKERS_V1: full-height steel staff locker with ray interaction.
\tvar locker: Variant = StaticBody3D.new()
\tlocker.set_script(InteractableScript)
\tlocker.action_id = "locker_hide"
\tlocker.prompt = "ШКАФ ДЛЯ УКРЫТИЯ %02d" % (index + 1)
\tlocker.position = Vector3(26.9, 0.0, z)
\tlocker.add_to_group("interactable")
\tvar collision := CollisionShape3D.new()
\tvar shape := BoxShape3D.new()
\tshape.size = Vector3(0.92, 1.95, 1.72)
\tcollision.shape = shape
\tcollision.position.y = 0.98
\tlocker.add_child(collision)
\t_box_mesh(locker, Vector3(0.82, 1.9, 1.62), Vector3.ZERO, steel, false)
\t_box_mesh(locker, Vector3(0.045, 1.78, 1.48), Vector3(-0.435, 0.0, 0.0), blue, false)
\t_box_mesh(locker, Vector3(0.025, 1.62, 0.035), Vector3(-0.465, 0.0, -0.57), brass, false)
\t_box_mesh(locker, Vector3(0.025, 1.62, 0.035), Vector3(-0.465, 0.0, 0.57), brass, false)
\tfor y in [0.55, 0.78, 1.0, 1.22, 1.44]:
\t\t_box_mesh(locker, Vector3(0.025, 0.025, 0.78), Vector3(-0.47, y - 0.98, 0.0), steel, false)
\t_box_mesh(locker, Vector3(0.035, 0.12, 0.08), Vector3(-0.49, 0.02, 0.55), brass, false)
\t_box_mesh(locker, Vector3(0.03, 0.06, 0.32), Vector3(-0.49, 0.70, 0.0), brass, false)
\t_box_mesh(locker, Vector3(0.03, 0.06, 0.32), Vector3(-0.49, 0.82, 0.0), brass, false)
\tvar plate := Label3D.new()
\tplate.text = "H-%02d" % (index + 1)
\tplate.position = Vector3(-0.49, 0.63, -0.40)
\tplate.rotation.y = -PI * 0.5
\tplate.font_size = 30
\tplate.pixel_size = 0.0018
\tplate.modulate = Color("d5c7a2")
\tlocker.add_child(plate)
\tadd_child(locker)
'''
    game = once(game, "\nfunc _build_expanded_wings() -> void:\n", "\n" + helper + "\nfunc _build_expanded_wings() -> void:\n", "locker helper")

    player = once(player, "var watch_inspecting := false\n", """var watch_inspecting := false
var hidden_in_locker := false
var locker_return_position := Vector3.ZERO
var locker_return_rotation := Vector3.ZERO
var locker_saved_collision_layer := 1
var locker_saved_collision_mask := 1
""", "player state")

    player = once(player, "\tif controls_locked:\n\t\tvelocity = Vector3.ZERO\n\t\treturn\n",
                  "\tif controls_locked:\n\t\tvelocity = Vector3.ZERO\n\t\tif hidden_in_locker and Input.is_action_just_pressed(\"interact\") and game != null:\n\t\t\tgame.try_interact()\n\t\treturn\n", "keyboard locker exit")

    overlay_anchor = "\t_build_puzzle_layer(layer)\n\tdawn_overlay = ColorRect.new()\n"
    overlay = """\t_build_puzzle_layer(layer)
\tvar locker_overlay := ColorRect.new()
\tlocker_overlay.name = "LockerInteriorOverlay"
\tlocker_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
\tlocker_overlay.color = Color(0.012, 0.016, 0.018, 0.96)
\tlocker_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
\tlocker_overlay.visible = false
\tlocker_overlay.z_index = 35
\thud.add_child(locker_overlay)
\tvar locker_message := Label.new()
\tlocker_message.text = "ВЫ ВНУТРИ ШКАФА\\n\\nНЕ ДВИГАЙТЕСЬ. ДОЖДИТЕСЬ, ПОКА ОН УЙДЁТ.\\n\\nНАЖМИТЕ «ВЗАИМОДЕЙСТВОВАТЬ», ЧТОБЫ ВЫЙТИ"
\tlocker_message.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
\tlocker_message.position = Vector2(-280, -90)
\tlocker_message.size = Vector2(560, 180)
\tlocker_message.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
\tlocker_message.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
\tlocker_message.add_theme_font_size_override("font_size", 22)
\tlocker_message.add_theme_color_override("font_color", Color("d8d0bc"))
\tlocker_overlay.add_child(locker_message)
\tset_meta("locker_overlay_ref", locker_overlay)
\tdawn_overlay = ColorRect.new()
"""
    game = once(game, overlay_anchor, overlay, "locker overlay")

    game = once(game, "func try_interact() -> void:\n\tvar architecture_target = _get_interactable()\n",
"""func try_interact() -> void:
\tif player != null and player.hidden_in_locker:
\t\t_exit_locker()
\t\treturn
\tvar architecture_target = _get_interactable()
""", "exit interaction")

    game = once(game, "func _update_interaction_prompt() -> void:\n\tvar found := _get_interactable()\n",
"""func _update_interaction_prompt() -> void:
\tif player != null and player.hidden_in_locker:
\t\tprompt_label.text = "ВЫ В ШКАФУ — НАЖМИТЕ, ЧТОБЫ ВЫЙТИ"
\t\tif interact_button != null:
\t\t\tinteract_button.visible = true
\t\t\tinteract_button.text = "ВЫЙТИ ИЗ ШКАФА"
\t\treturn
\tvar found := _get_interactable()
""", "hidden prompt")

    game = once(game, "func handle_interaction(action_id: String, source: GameInteractable) -> void:\n\tif mode == \"day\":\n",
"""func handle_interaction(action_id: String, source: GameInteractable) -> void:
\tif action_id == "locker_hide":
\t\tif mode == "night" and player != null and not player.hidden_in_locker:
\t\t\t_enter_locker(source)
\t\telse:
\t\t\tshow_dialogue([{"speaker":"ИВАН","text":"Лучше не прятаться здесь во время дневной смены."}])
\t\treturn
\tif mode == "day":
""", "locker action")

    locker_methods = '''
func _enter_locker(source: GameInteractable) -> void:
\tif player == null or source == null or player.hidden_in_locker:
\t\treturn
\tplayer.locker_return_position = player.global_position
\tplayer.locker_return_rotation = player.rotation
\tplayer.locker_saved_collision_layer = player.collision_layer
\tplayer.locker_saved_collision_mask = player.collision_mask
\tplayer.hidden_in_locker = true
\tplayer.global_position = source.global_position + Vector3(-1.05, 0.0, 0.0)
\tplayer.rotation.y = -PI * 0.5
\tplayer.velocity = Vector3.ZERO
\tplayer.controls_locked = true
\tplayer.collision_layer = 0
\tplayer.collision_mask = 0
\tplayer.visible = false
\tif player.camera != null:
\t\tplayer.camera.current = true
\t\tplayer.camera.position = Vector3(0, 1.55, 0)
\tvar overlay = get_meta("locker_overlay_ref", null)
\tif is_instance_valid(overlay):
\t\toverlay.visible = true
\tif interact_button != null:
\t\tinteract_button.visible = true
\t\tinteract_button.text = "ВЫЙТИ ИЗ ШКАФА"
\tif prompt_label != null:
\t\tprompt_label.text = "ВЫ В ШКАФУ — НЕ ДВИГАЙТЕСЬ"
\t_play_sfx("door_rattle")

func _exit_locker() -> void:
\tif player == null or not player.hidden_in_locker:
\t\treturn
\tplayer.hidden_in_locker = false
\tplayer.visible = true
\tplayer.collision_layer = player.locker_saved_collision_layer
\tplayer.collision_mask = player.locker_saved_collision_mask
\tplayer.global_position = player.locker_return_position
\tplayer.rotation = player.locker_return_rotation
\tplayer.controls_locked = false
\tif player.camera != null:
\t\tplayer.camera.current = true
\tvar overlay = get_meta("locker_overlay_ref", null)
\tif is_instance_valid(overlay):
\t\toverlay.visible = false
\tif interact_button != null:
\t\tinteract_button.text = "ОСМОТРЕТЬ / ВЗЯТЬ"
\t\tinteract_button.visible = false
\tif prompt_label != null:
\t\tprompt_label.text = ""
\t_play_sfx("metal")
'''
    game = once(game, "\nfunc _update_interaction_prompt() -> void:\n", "\n" + locker_methods + "\nfunc _update_interaction_prompt() -> void:\n", "locker methods")

    mascot = once(mascot, "var ai_step_clock := 0.0\n", "var ai_step_clock := 0.0\nvar locker_search_clock := 0.0\n", "mascot search state")
    mascot = once(mascot, "\tif distance < aggro:\n\t\tvar ray_start := global_position + Vector3(0, 1.2, 0)\n",
                  "\tif not player.hidden_in_locker and distance < aggro:\n\t\tvar ray_start := global_position + Vector3(0, 1.2, 0)\n", "mascot sight")
    mascot = once(mascot, "\telif distance < 10.0 and Input.is_action_pressed(\"run\"):\n",
                  "\telif not player.hidden_in_locker and distance < 10.0 and Input.is_action_pressed(\"run\"):\n", "mascot hearing")
    search = """\tif player.hidden_in_locker:
\t\tawareness = 0.0
\t\tinvestigate_timer = 0.0
\t\tsearch_timer = 0.0
\t\tstate = "patrol"
\t\tif distance < 2.0:
\t\t\tlocker_search_clock += delta
\t\t\tvelocity.x = move_toward(velocity.x, 0.0, 8.0 * delta)
\t\t\tvelocity.z = move_toward(velocity.z, 0.0, 8.0 * delta)
\t\t\tmove_and_slide()
\t\t\tif locker_search_clock >= 4.8:
\t\t\t\tgame._exit_locker()
\t\t\t\tgame.trigger_jumpscare(mascot_id)
\t\t\treturn
\t\tlocker_search_clock = 0.0
\telse:
\t\tlocker_search_clock = 0.0
\tif not player.hidden_in_locker and distance < 1.35 and attack_cooldown <= 0.0 and state == "chase":
"""
    mascot = once(mascot, "\tif distance < 1.35 and attack_cooldown <= 0.0 and state == \"chase\":\n", search, "mascot locker search")

    for path, data in ((gp, game), (pp, player), (mp, mascot)):
        path.write_text(data, encoding="utf-8")
    print("Added six working hide lockers, touch exit UI, player restoration and mascot locker-search risk.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: pererabotka_hide_lockers.py PROJECT_DIR")
    apply(Path(sys.argv[1]))
