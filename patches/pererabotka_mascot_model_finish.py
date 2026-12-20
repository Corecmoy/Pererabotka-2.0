from pathlib import Path
import sys

root = Path(sys.argv[1])
path = root / "scripts" / "mascot.gd"
s = path.read_text(encoding="utf-8")
marker = "HOPPER RABBIT COSTUME MODEL PASS"
if marker in s:
    print("Rabbit costume model pass already applied.")
    raise SystemExit(0)

anchor = "\tfor side in [-1.0, 1.0]:\n\t\tvar arm := CapsuleMesh.new()"
if anchor not in s:
    raise SystemExit("Mascot limb assembly anchor not found; refusing unsafe edit.")

detail = r'''
	# HOPPER RABBIT COSTUME MODEL PASS.
	# Hopper is a human character in the story; this mascot mesh is the rabbit suit he wears.
	match mascot_id:
		"Hopper":
			# Tall paired rabbit ears with inner fabric panels and stitched seams.
			for side in [-1.0, 1.0]:
				var ear := CapsuleMesh.new()
				ear.radius = 0.145
				ear.height = 0.92
				var ear_node := _part(root_visual, ear, Vector3(side * 0.27, 2.72, 0.02), _mat(Color("655b50"), 0.88), Vector3(0.82, 1.0, 0.62))
				ear_node.rotation.z = side * -0.13
				var inner := CapsuleMesh.new()
				inner.radius = 0.068
				inner.height = 0.68
				var inner_node := _part(root_visual, inner, Vector3(side * 0.27, 2.75, -0.105), _mat(Color("a77b78"), 0.94), Vector3(0.78, 1.0, 0.30))
				inner_node.rotation.z = side * -0.13
			# Rabbit muzzle, nose and pronounced lower jaw belong to the costume head.
			var muzzle := SphereMesh.new()
			muzzle.radius = 0.22
			_part(root_visual, muzzle, Vector3(0, 1.78, -0.54), _mat(Color("b8ad9c"), 0.92), Vector3(1.35, 0.72, 0.62))
			var nose := SphereMesh.new()
			nose.radius = 0.075
			_part(root_visual, nose, Vector3(0, 1.88, -0.70), _mat(Color("4a3435"), 0.42, 0.08))
			for side in [-1.0, 1.0]:
				var cheek := SphereMesh.new()
				cheek.radius = 0.19
				_part(root_visual, cheek, Vector3(side * 0.28, 1.82, -0.43), _mat(Color("786b5d"), 0.91), Vector3(1.0, 0.80, 0.55))
				var eye_socket := SphereMesh.new()
				eye_socket.radius = 0.13
				_part(root_visual, eye_socket, Vector3(side * 0.19, 2.08, -0.43), _mat(Color("282b2a"), 0.36, 0.12), Vector3(1.0, 0.85, 0.42))
			# Worn mascot suit: stitched chest panel, shoulder pads and fabric fasteners.
			var chest_panel := BoxMesh.new()
			chest_panel.size = Vector3(0.66, 0.62, 0.10)
			_part(root_visual, chest_panel, Vector3(0, 1.08, -0.39), _mat(Color("776b5b"), 0.96), Vector3(1.0, 1.0, 0.72))
			var bib := BoxMesh.new()
			bib.size = Vector3(0.38, 0.22, 0.035)
			_part(root_visual, bib, Vector3(0, 1.36, -0.46), _mat(Color("b5a58b"), 0.9), Vector3(1.0, 1.0, 0.6))
			for side in [-1.0, 1.0]:
				var shoulder := SphereMesh.new()
				shoulder.radius = 0.29
				_part(root_visual, shoulder, Vector3(side * 0.55, 1.42, 0), _mat(Color("62594e"), 0.94), Vector3(1.0, 0.85, 0.88))
				for stitch in range(4):
					var seam := BoxMesh.new()
					seam.size = Vector3(0.035, 0.018, 0.018)
					_part(root_visual, seam, Vector3(side * 0.31, 0.88 + float(stitch) * 0.12, -0.47), _mat(Color("c2ad8d"), 0.98))
			# Metal jaw hinge details are exposed through damaged fabric around the mouth.
			var jaw := BoxMesh.new()
			jaw.size = Vector3(0.54, 0.14, 0.12)
			_part(root_visual, jaw, Vector3(0, 1.62, -0.52), _mat(Color("8e8d82"), 0.42, 0.62))
			for side in [-1.0, 1.0]:
				var hinge := CylinderMesh.new()
				hinge.top_radius = 0.055
				hinge.bottom_radius = 0.055
				hinge.height = 0.10
				var hinge_node := _part(root_visual, hinge, Vector3(side * 0.29, 1.64, -0.57), _mat(Color("b64b3f"), 0.28, 0.62))
				hinge_node.rotation.z = PI * 0.5
			# Frayed costume patches and a small HOPPER company badge.
			var patch := BoxMesh.new()
			patch.size = Vector3(0.20, 0.15, 0.025)
			_part(root_visual, patch, Vector3(0.30, 1.17, -0.47), _mat(Color("3c3934"), 0.98))
			var badge := BoxMesh.new()
			badge.size = Vector3(0.24, 0.12, 0.025)
			_part(root_visual, badge, Vector3(-0.25, 1.36, -0.47), _mat(Color("b7a37d"), 0.38, 0.32))
			# Rabbit tail at the back of the suit.
			var tail := SphereMesh.new()
			tail.radius = 0.16
			_part(root_visual, tail, Vector3(0, 0.78, 0.48), _mat(Color("9a8d7b"), 0.96), Vector3(1.0, 1.0, 0.8))
		"Bublik":
			# Hamster silhouette: round cheek pouches and short rounded ears.
			for side in [-1.0, 1.0]:
				var pouch := SphereMesh.new()
				pouch.radius = 0.22
				_part(root_visual, pouch, Vector3(side * 0.30, 1.78, -0.45), _mat(Color("c2a982"), 0.96), Vector3(1.0, 0.78, 0.70))
				var ear := SphereMesh.new()
				ear.radius = 0.13
				_part(root_visual, ear, Vector3(side * 0.34, 2.34, -0.02), _mat(Color("9b7968"), 0.96), Vector3(1.0, 1.12, 0.48))
			var nose := SphereMesh.new()
			nose.radius = 0.055
			_part(root_visual, nose, Vector3(0, 1.79, -0.65), _mat(Color("8e6260"), 0.5))
		"Madam Saldo":
			# Parrot woman: layered feather crest and curved beak on a feminine mascot silhouette.
			for i in range(5):
				var feather := CapsuleMesh.new()
				feather.radius = 0.085
				feather.height = 0.48
				var feather_node := _part(root_visual, feather, Vector3(-0.22 + float(i) * 0.11, 2.48 + absf(2.0 - float(i)) * 0.035, -0.02), _mat([Color("9b493c"), Color("c28a42"), Color("4c7760"), Color("a64e43"), Color("c28a42")][i], 0.88))
				feather_node.rotation.z = (float(i) - 2.0) * 0.20
			for side in [-1.0, 1.0]:
				var wing := SphereMesh.new()
				wing.radius = 0.27
				_part(root_visual, wing, Vector3(side * 0.57, 1.30, 0.0), _mat(Color("9a5142"), 0.93), Vector3(0.55, 1.2, 0.35))
			var beak := PrismMesh.new()
			beak.size = Vector3(0.24, 0.20, 0.28)
			_part(root_visual, beak, Vector3(0, 1.86, -0.56), _mat(Color("c58a38"), 0.52, 0.08))
		"Ping":
			# Penguin: broad white belly, flipper arms, short beak and webbed feet.
			var belly := SphereMesh.new()
			belly.radius = 0.39
			_part(root_visual, belly, Vector3(0, 1.02, -0.34), _mat(Color("d6d3c7"), 0.95), Vector3(0.92, 1.24, 0.30))
			var beak := PrismMesh.new()
			beak.size = Vector3(0.22, 0.14, 0.24)
			_part(root_visual, beak, Vector3(0, 1.86, -0.53), _mat(Color("c58a36"), 0.54))
			for side in [-1.0, 1.0]:
				var flipper := CapsuleMesh.new()
				flipper.radius = 0.13
				flipper.height = 0.78
				var flipper_node := _part(root_visual, flipper, Vector3(side * 0.57, 1.08, 0), _mat(Color("20292b"), 0.88), Vector3(0.72, 1.0, 0.58))
				flipper_node.rotation.z = side * -0.24
				var foot := BoxMesh.new()
				foot.size = Vector3(0.34, 0.12, 0.40)
				_part(root_visual, foot, Vector3(side * 0.20, 0.16, -0.12), _mat(Color("b87b32"), 0.62))
'''
s = s.replace(anchor, detail + "\n" + anchor, 1)
path.write_text(s, encoding="utf-8")
print("Added species-specific 3D silhouettes; Hopper is explicitly a human wearing a rabbit mascot suit.")
