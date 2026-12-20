from pathlib import Path
import sys

root = Path(sys.argv[1])
p = root / "scripts/mascot.gd"
s = p.read_text(encoding="utf-8")
marker = "\tfor side in [-1.0, 1.0]:\n\t\tvar arm := CapsuleMesh.new()"
if "HOPPER ORIGINAL DESIGN PASS" in s:
    print("Original mascot design pass already applied.")
    raise SystemExit(0)
if marker not in s:
    raise SystemExit("Mascot arm insertion point not found.")

design = r'''
	# HOPPER ORIGINAL DESIGN PASS: each mascot receives a distinct silhouette language,
	# handmade industrial details and its own company-era visual identity.
	match mascot_id:
		"Bublik":
			var bib := BoxMesh.new()
			bib.size = Vector3(0.52, 0.42, 0.10)
			_part(root_visual, bib, Vector3(0, 1.18, -0.43), _mat(Color("6e3d35"), 0.68, 0.12))
			var badge := SphereMesh.new()
			badge.radius = 0.105
			_part(root_visual, badge, Vector3(0, 1.20, -0.51), _mat(Color("d4b77a"), 0.3, 0.65))
			for side in [-1.0, 1.0]:
				var patch := BoxMesh.new()
				patch.size = Vector3(0.20, 0.26, 0.035)
				var patch_node := _part(root_visual, patch, Vector3(side * 0.34, 1.02, -0.31), _mat(Color("806b50")))
				patch_node.rotation.z = side * -0.18
				for seam in range(3):
					var stitch := BoxMesh.new()
					stitch.size = Vector3(0.045, 0.018, 0.018)
					_part(root_visual, stitch, Vector3(side * (0.34 + float(seam % 2) * 0.03), 0.94 + float(seam) * 0.075, -0.34), eye_mat)
		"Miss Murr":
			for side in [-1.0, 1.0]:
				_part(root_visual, SphereMesh.new(), Vector3(side * 0.18, 1.80, -0.58), _mat(Color("c2b9a9")), Vector3(0.72, 0.55, 0.42))
				for whisker in range(3):
					var whisker_bar := BoxMesh.new()
					whisker_bar.size = Vector3(0.48, 0.018, 0.018)
					var whisker_node := _part(root_visual, whisker_bar, Vector3(side * 0.46, 1.77 + float(whisker - 1) * 0.09, -0.59), eye_mat)
					whisker_node.rotation.z = side * (0.10 + float(whisker - 1) * 0.10)
				_part(root_visual, SphereMesh.new(), Vector3(side * 0.43, 2.58, -0.12), _mat(Color("b47e79")), Vector3(0.40, 0.68, 0.16))
			_part(root_visual, SphereMesh.new(), Vector3(0, 1.84, -0.72), _mat(Color("a86e70"), 0.25), Vector3(0.10, 0.075, 0.07))
		"Madam Saldo":
			var collar := TorusMesh.new()
			collar.inner_radius = 0.34
			collar.outer_radius = 0.47
			collar.rings = 12
			collar.ring_segments = 24
			var collar_node := _part(root_visual, collar, Vector3(0, 1.45, 0), _mat(Color("6e5144"), 0.72))
			collar_node.rotation.x = PI * 0.5
			for i in range(7):
				var pearl := SphereMesh.new()
				pearl.radius = 0.065
				var angle := PI + float(i) * PI / 6.0
				_part(root_visual, pearl, Vector3(cos(angle) * 0.43, 1.43, sin(angle) * 0.43), _mat(Color("d4c7a6"), 0.22, 0.25))
			var hat_band := CylinderMesh.new()
			hat_band.top_radius = 0.42
			hat_band.bottom_radius = 0.42
			hat_band.height = 0.09
			_part(root_visual, hat_band, Vector3(0, 2.57, 0), _mat(Color("a47d59"), 0.4, 0.1))
		"Ping":
			var casing := BoxMesh.new()
			casing.size = Vector3(0.94, 0.78, 0.22)
			_part(root_visual, casing, Vector3(0, 1.98, -0.40), _mat(Color("26383b"), 0.38, 0.62))
			var glass := BoxMesh.new()
			glass.size = Vector3(0.76, 0.57, 0.035)
			_part(root_visual, glass, Vector3(0, 1.99, -0.535), _mat(Color("101d20"), 0.16, 0.35, Color("153a3e")))
			for i in range(5):
				var scanline := BoxMesh.new()
				scanline.size = Vector3(0.66, 0.012, 0.012)
				_part(root_visual, scanline, Vector3(0, 1.78 + float(i) * 0.095, -0.56), _mat(Color("65a3a0"), 0.2, 0.0, Color("2c716e")))
			for side in [-1.0, 1.0]:
				var cable := CylinderMesh.new()
				cable.top_radius = 0.035
				cable.bottom_radius = 0.035
				cable.height = 0.18
				_part(root_visual, cable, Vector3(side * 0.53, 1.02, -0.18), dark_mat)
			var speaker := BoxMesh.new()
			speaker.size = Vector3(0.42, 0.18, 0.04)
			_part(root_visual, speaker, Vector3(0, 0.88, -0.54), dark_mat)
			for i in range(5):
				var slot := BoxMesh.new()
				slot.size = Vector3(0.025, 0.12, 0.018)
				_part(root_visual, slot, Vector3(-0.15 + float(i) * 0.075, 0.88, -0.57), _mat(Color("91a5a0"), 0.35, 0.55))
		"Hopper":
			var jaw := BoxMesh.new()
			jaw.size = Vector3(0.62, 0.18, 0.16)
			_part(root_visual, jaw, Vector3(0, 1.55, -0.55), _mat(Color("9a9587"), 0.42, 0.48))
			for side in [-1.0, 1.0]:
				var cheek := BoxMesh.new()
				cheek.size = Vector3(0.20, 0.52, 0.20)
				var cheek_node := _part(root_visual, cheek, Vector3(side * 0.49, 1.88, -0.32), _mat(Color("8f897c"), 0.48, 0.4))
				cheek_node.rotation.z = side * -0.12
				var bolt := CylinderMesh.new()
				bolt.top_radius = 0.045
				bolt.bottom_radius = 0.045
				bolt.height = 0.09
				_part(root_visual, bolt, Vector3(side * 0.50, 1.91, -0.47), _mat(Color("b34b3f"), 0.24, 0.6))
			for i in range(4):
				var jaw_grille := BoxMesh.new()
				jaw_grille.size = Vector3(0.035, 0.11, 0.025)
				_part(root_visual, jaw_grille, Vector3(-0.13 + float(i) * 0.087, 1.55, -0.64), dark_mat)
			var serial := BoxMesh.new()
			serial.size = Vector3(0.48, 0.22, 0.045)
			_part(root_visual, serial, Vector3(0, 1.16, -0.48), _mat(Color("a69d88"), 0.4, 0.5))
			for i in range(3):
				var serial_bar := BoxMesh.new()
				serial_bar.size = Vector3(0.045, 0.11, 0.018)
				_part(root_visual, serial_bar, Vector3(-0.10 + float(i) * 0.10, 1.16, -0.51), _mat(Color("252a2a")))
'''
s = s.replace(marker, design + "\n" + marker, 1)
p.write_text(s, encoding="utf-8")
print("Added five original HOPPER mascot design passes with custom silhouettes and mechanical details.")
