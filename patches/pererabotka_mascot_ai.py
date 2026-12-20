from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts/mascot.gd"
source = path.read_text(encoding="utf-8")

if "var awareness := 0.0" not in source:
    source = source.replace(
        "var eye_glow := false\n",
        """var eye_glow := false
var awareness := 0.0
var last_known_player_position := Vector3.ZERO
var investigate_timer := 0.0
var search_timer := 0.0
var search_phase := 0
var search_origin := Vector3.ZERO
var ai_step_clock := 0.0
""",
        1,
    )

start = source.index("func _physics_process(delta: float) -> void:")
replacement = r'''func _physics_process(delta: float) -> void:
	if game == null or player == null or game.mode != "night" or not active_nights.has(game.night_number):
		velocity = Vector3.ZERO
		return

	if game.camera_open:
		velocity.x = move_toward(velocity.x, 0.0, 6.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 6.0 * delta)
		move_and_slide()
		return

	var distance := global_position.distance_to(player.global_position)
	var to_player := player.global_position - global_position
	var flat_to_player := Vector3(to_player.x, 0.0, to_player.z)
	var can_see_player := false
	var aggro := 8.0
	match mascot_id:
		"Bublik":
			aggro = 7.0 if not player.flashlight_on else 9.0
		"Miss Murr":
			aggro = 9.5
		"Madam Saldo":
			aggro = 6.0 if not Input.is_action_pressed("run") else 10.0
		"Ping":
			aggro = 11.0 if game.power < 55.0 else 7.0
		"Hopper":
			aggro = 13.0

	if mascot_id == "Miss Murr" and player.flashlight_on and distance < 10.0:
		state = "stunned"
		velocity.x = move_toward(velocity.x, 0.0, 8.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 8.0 * delta)
		move_and_slide()
		return

	if distance < aggro:
		var ray_start := global_position + Vector3(0, 1.2, 0)
		var ray_end := player.global_position + Vector3(0, 1.2, 0)
		var query := PhysicsRayQueryParameters3D.create(ray_start, ray_end)
		query.collision_mask = 1
		query.exclude = [get_rid(), player.get_rid()]
		can_see_player = get_world_3d().direct_space_state.intersect_ray(query).is_empty()

	# Detection is not binary: sprinting is audible, while a clear view rapidly
	# raises suspicion. Each mascot keeps the last place it actually saw the player.
	if can_see_player:
		last_known_player_position = player.global_position
		var sight_gain := 1.55 if distance < aggro * 0.55 else 0.9
		if mascot_id == "Hopper":
			sight_gain *= 1.25
		awareness = minf(1.0, awareness + delta * sight_gain)
		investigate_timer = 7.5 if mascot_id == "Hopper" else 5.0
	elif distance < 10.0 and Input.is_action_pressed("run"):
		last_known_player_position = player.global_position
		awareness = minf(1.0, awareness + delta * 0.48)
		investigate_timer = maxf(investigate_timer, 3.0)
	else:
		awareness = maxf(0.0, awareness - delta * 0.22)

	if awareness >= 0.62 or distance < 1.25:
		state = "chase"
	elif investigate_timer > 0.0:
		investigate_timer = maxf(0.0, investigate_timer - delta)
		state = "investigate"
	elif search_timer > 0.0:
		search_timer = maxf(0.0, search_timer - delta)
		state = "search"
	else:
		state = "patrol"
		awareness = minf(awareness, 0.35)

	if distance < 1.35 and attack_cooldown <= 0.0 and state == "chase":
		attack_cooldown = 5.0
		game.trigger_jumpscare(mascot_id)
		return

	var target := global_position
	var target_speed := 0.0
	match state:
		"chase":
			target = player.global_position
			match mascot_id:
				"Bublik":
					target_speed = 2.0 if not player.flashlight_on else 2.65
				"Miss Murr":
					target_speed = 2.35
				"Madam Saldo":
					target_speed = 1.65 if not Input.is_action_pressed("run") else 2.35
				"Ping":
					target_speed = 2.55
				"Hopper":
					target_speed = 3.1
		"investigate":
			target = last_known_player_position
			target_speed = 1.55 if mascot_id != "Hopper" else 2.0
			if global_position.distance_to(target) < 1.0:
				investigate_timer = 0.0
				search_timer = 4.5
				search_origin = global_position
				search_phase = 0
		"search":
			ai_step_clock -= delta
			if ai_step_clock <= 0.0:
				ai_step_clock = 1.25
				search_phase = (search_phase + 1) % 4
			var offsets := [
				Vector3(1.8, 0, 0),
				Vector3(0, 0, 1.8),
				Vector3(-1.8, 0, 0),
				Vector3(0, 0, -1.8)
			]
			target = search_origin + offsets[search_phase]
			target_speed = 0.9
		_:
			if route_points.is_empty():
				target = global_position
			else:
				target = route_points[route_index]
				target_speed = 1.0 + float(game.night_number) * 0.08
				if global_position.distance_to(target) < 0.8:
					route_index = (route_index + 1) % route_points.size()
					target = route_points[route_index]

	var flat_target := Vector3(target.x, global_position.y, target.z)
	var direction := flat_target - global_position
	direction.y = 0.0
	if direction.length() > 0.06 and target_speed > 0.0:
		direction = direction.normalized()
		# Lightweight local steering keeps the mascots from walking directly
		# into nearby walls without requiring expensive per-frame pathfinding.
		var probe_origin := global_position + Vector3(0, 1.0, 0)
		var forward_query := PhysicsRayQueryParameters3D.create(
			probe_origin,
			probe_origin + direction * 1.05
		)
		forward_query.collision_mask = 1
		forward_query.exclude = [get_rid()]
		var forward_hit := get_world_3d().direct_space_state.intersect_ray(forward_query)
		if not forward_hit.is_empty():
			var left_dir := Vector3(-direction.z, 0, direction.x)
			var right_dir := Vector3(direction.z, 0, -direction.x)
			var left_query := PhysicsRayQueryParameters3D.create(probe_origin, probe_origin + left_dir * 1.2)
			var right_query := PhysicsRayQueryParameters3D.create(probe_origin, probe_origin + right_dir * 1.2)
			left_query.collision_mask = 1
			right_query.collision_mask = 1
			left_query.exclude = [get_rid()]
			right_query.exclude = [get_rid()]
			var left_clear := get_world_3d().direct_space_state.intersect_ray(left_query).is_empty()
			var right_clear := get_world_3d().direct_space_state.intersect_ray(right_query).is_empty()
			if left_clear and not right_clear:
				direction = (direction + left_dir * 1.35).normalized()
			elif right_clear and not left_clear:
				direction = (direction + right_dir * 1.35).normalized()
			elif left_clear and right_clear:
				direction = (direction + (left_dir if route_index % 2 == 0 else right_dir) * 0.8).normalized()
			else:
				direction = Vector3.ZERO

		velocity.x = direction.x * target_speed
		velocity.z = direction.z * target_speed
		if direction.length() > 0.05:
			look_at(global_position + direction, Vector3.UP)
	else:
		velocity.x = move_toward(velocity.x, 0.0, 6.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 6.0 * delta)

	if state == "chase" and distance < 8.0:
		step_clock -= delta
		if step_clock <= 0.0:
			step_clock = 1.65 if mascot_id != "Hopper" else 1.1
			game._play_sfx("steps")
	else:
		step_clock = maxf(0.0, step_clock - delta)

	if not is_on_floor():
		velocity.y -= 20.0 * delta
	else:
		velocity.y = -0.1
	move_and_slide()
'''
source = source[:start] + replacement + "\n"
path.write_text(source, encoding="utf-8")
print("Added graduated detection, last-known-position investigation, search sweeps and lightweight wall steering for all mascots.")
