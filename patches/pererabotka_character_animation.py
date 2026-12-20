from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts/mascot.gd"
s = path.read_text(encoding="utf-8")
if "HOPPER CHARACTER ANIMATION OVERHAUL" in s:
    print("Character animation overhaul already applied.")
    raise SystemExit(0)

s = s.replace("var tail_node: MeshInstance3D\n", "var tail_node: MeshInstance3D\nvar head_node: MeshInstance3D\nvar mouth_node: MeshInstance3D\nvar ear_nodes: Array[MeshInstance3D] = []\n", 1)
s = s.replace("\t_part(root_visual, head, Vector3(0, 1.95, -0.02), body_mat, Vector3(1.0, 0.9, 0.82))", "\thead_node = _part(root_visual, head, Vector3(0, 1.95, -0.02), body_mat, Vector3(1.0, 0.9, 0.82))", 1)
s = s.replace("\t\t_part(root_visual, ear, Vector3(side * 0.43, 2.36, 0), dark_mat, Vector3(0.8, 1.25, 0.55))", "\t\tvar ear_part := _part(root_visual, ear, Vector3(side * 0.43, 2.36, 0), dark_mat, Vector3(0.8, 1.25, 0.55))\n\t\tear_nodes.append(ear_part)", 1)
s = s.replace("\t_part(root_visual, mouth, Vector3(0, 1.72, -0.48), dark_mat)", "\tmouth_node = _part(root_visual, mouth, Vector3(0, 1.72, -0.48), dark_mat)", 1)

old = """\tif root_visual:
\t\troot_visual.position.y = sin(anim_clock * (3.2 if mascot_id != "Hopper" else 1.5)) * (0.045 if mascot_id != "Hopper" else 0.018)
\t\troot_visual.rotation.z = sin(anim_clock * 1.7) * (0.035 if mascot_id != "Hopper" else 0.012)
\t\tfor i in eye_nodes.size():
\t\t\tvar blink := absf(sin(anim_clock * (0.8 if mascot_id != "Hopper" else 1.9) + i * PI))
\t\t\teye_nodes[i].scale = Vector3(1.0, 0.18 if blink > 0.995 else 1.0 + blink * 0.08, 0.5)
\t\tfor i in arm_nodes.size():
\t\t\tarm_nodes[i].rotation.z = (-1.0 if i == 0 else 1.0) * (0.28 + sin(anim_clock * 2.0 + i * PI) * 0.12)
\t\tfor i in leg_nodes.size():
\t\t\tleg_nodes[i].rotation.x = sin(anim_clock * 2.2 + i * PI) * 0.13
\t\tif tail_node:
\t\t\ttail_node.rotation.y = sin(anim_clock * 3.0) * 0.32
"""
new = """\tif root_visual:
\t\t# HOPPER CHARACTER ANIMATION OVERHAUL: lightweight procedural acting, no heavy rigs.
\t\tvar planar_speed := Vector2(velocity.x, velocity.z).length()
\t\tvar moving := planar_speed > 0.16
\t\tvar chasing := state == "chase"
\t\tvar gait_rate := 7.2 if chasing else 5.0
\t\tvar gait_amount := clampf(planar_speed / 2.5, 0.0, 1.0) if moving else 0.0
\t\tvar idle_rate := 1.35 if mascot_id == "Hopper" else 2.2
\t\troot_visual.position.y = sin(anim_clock * (gait_rate if moving else idle_rate)) * (0.065 * gait_amount if moving else (0.018 if mascot_id == "Hopper" else 0.032))
\t\troot_visual.rotation.z = sin(anim_clock * (gait_rate * 0.5 if moving else idle_rate * 0.7)) * (0.045 * gait_amount if moving else (0.012 if mascot_id == "Hopper" else 0.025))
\t\tif head_node != null:
\t\t\tvar head_sway := sin(anim_clock * (gait_rate * 0.42 if moving else idle_rate * 0.55))
\t\t\thead_node.rotation.y = head_sway * (0.10 if mascot_id == "Miss Murr" else 0.045)
\t\t\thead_node.rotation.x = (-0.10 if chasing else 0.025) + sin(anim_clock * 0.8) * 0.025
\t\tfor i in eye_nodes.size():
\t\t\tvar blink := absf(sin(anim_clock * (0.8 if mascot_id != "Hopper" else 1.9) + i * PI))
\t\t\teye_nodes[i].scale = Vector3(1.0, 0.18 if blink > 0.995 else 1.0 + blink * 0.08, 0.5)
\t\tfor i in arm_nodes.size():
\t\t\tvar side_sign := -1.0 if i == 0 else 1.0
\t\t\tvar swing := sin(anim_clock * gait_rate + i * PI) * (0.48 if chasing else 0.34) * gait_amount
\t\t\tvar idle_pose := 0.28 if mascot_id != "Hopper" else 0.12
\t\t\tarm_nodes[i].rotation.z = side_sign * (idle_pose + swing + sin(anim_clock * idle_rate + i * PI) * 0.035)
\t\t\tarm_nodes[i].rotation.x = (0.18 if chasing else 0.0) + cos(anim_clock * gait_rate + i * PI) * 0.16 * gait_amount
\t\tfor i in leg_nodes.size():
\t\t\tleg_nodes[i].rotation.x = sin(anim_clock * gait_rate + i * PI) * (0.48 if chasing else 0.36) * gait_amount
\t\tfor i in ear_nodes.size():
\t\t\tvar ear_flick := sin(anim_clock * (5.0 if mascot_id == "Miss Murr" else 1.8) + i * PI)
\t\t\tear_nodes[i].rotation.z = ear_flick * (0.11 if mascot_id == "Miss Murr" else 0.025)
\t\tif mouth_node != null and chasing:
\t\t\tmouth_node.scale.y = 1.0 + absf(sin(anim_clock * 8.0)) * (0.7 if mascot_id == "Hopper" else 0.35)
\t\telif mouth_node != null:
\t\t\tmouth_node.scale.y = 1.0
\t\tif tail_node:
\t\t\tvar tail_speed := 5.2 if mascot_id == "Miss Murr" else 2.8
\t\t\ttail_node.rotation.y = sin(anim_clock * tail_speed) * (0.48 if moving else 0.32)
"""
if old not in s:
    raise SystemExit("Could not find original mascot animation block; no changes made.")
s = s.replace(old, new, 1)
path.write_text(s, encoding="utf-8")
print("Added per-character procedural idle, walk, chase, head, ear, jaw, arm, leg and tail animation.")
