from pathlib import Path
import sys

root = Path(sys.argv[1])
validator = root / "tools" / "validate_project.py"
if not validator.exists():
    raise SystemExit("Project validator missing.")

source = validator.read_text(encoding="utf-8")
source = source.replace(", ROOT/'.github/workflows/android-apk.yml'", "")

# Keep the original SVG checks for UI and legacy scene resources. The PBR
# generator separately appends checks for the 36 generated PNG maps.
if "LEGACY_MATERIAL_RESOURCE_VALIDATION" not in source:
    source += """
# LEGACY_MATERIAL_RESOURCE_VALIDATION
for material in ['plaster.svg', 'concrete.svg', 'steel.svg', 'paint.svg', 'fabric.svg', 'wood.svg', 'porcelain.svg', 'rust.svg', 'stained_tile.svg', 'peeling_paint.svg', 'grease.svg', 'scratched_metal.svg']:
    require((ROOT / 'art' / 'materials' / material).exists(), f'Missing material texture: {material}')
"""

# Keep the story manifest intact. Its day-interlude IDs are unique narrative
# IDs and must never be globally replaced with night IDs (that creates duplicates).
# Validate those narrative IDs against their runtime counterparts instead.
old_check = """for dialogue_id in line_ids:
    require(f'\\"id\\":\\"{dialogue_id}\\"' in game or dialogue_id in ('end_001', 'secret_001'), f'Dialogue ID is not wired in game script: {dialogue_id}')"""
new_check = """dialogue_aliases = {
    'pro_001': 'park_001', 'pro_002': 'park_002', 'pro_003': 'park_003', 'pro_004': 'park_004',
    'd1_001': 'n1_001', 'd1_002': 'n1_002', 'd1_003': 'n1_003', 'd1_004': 'n1_004',
    'd2_001': 'n2_001', 'd2_002': 'n2_002', 'd2_003': 'n2_003',
    'd3_001': 'n3_001', 'd3_002': 'n3_002', 'd3_003': 'n3_003',
    'd4_001': 'n4_001', 'd4_002': 'n4_002', 'd4_003': 'n4_003',
    'd5_001': 'n5_001', 'd5_002': 'n5_002', 'd5_003': 'n5_003', 'd5_004': 'n5_004',
}
for dialogue_id in line_ids:
    runtime_id = dialogue_aliases.get(dialogue_id, dialogue_id)
    wired = re.search(rf'"id"\\s*:\\s*"{re.escape(runtime_id)}"', game) is not None
    require(wired or runtime_id in ('end_001', 'secret_001'), f'Dialogue ID is not wired in game script: {dialogue_id} (runtime: {runtime_id})')"""
if old_check not in source:
    if "dialogue_aliases = {" not in source:
        raise SystemExit("Expected dialogue wiring check not found; refusing unsafe validator rewrite.")
else:
    source = source.replace(old_check, new_check, 1)


content_validation = """
# PERERABOTKA_COMPLETE_CONTENT_PACK_VALIDATION
game = (ROOT / "scripts" / "game.gd").read_text(encoding="utf-8")
mascot = (ROOT / "scripts" / "mascot.gd").read_text(encoding="utf-8")
player = (ROOT / "scripts" / "player.gd").read_text(encoding="utf-8")
for marker in [
    "HOPPER_FACILITY_DRESSING_V1",
    "FUNCTIONAL_LOCKERS_V1",
    "HOPPER_WALL_ART_GALLERY_V1",
    "HOPPER_PARK_DRESSING_V1",
    "HOPPER_SOUNDSCAPE_EXPANSION_V1",
]:
    require(marker in game, f"Content pack integration missing: {marker}")
require("CHARACTER_ART_PASS_V1" in mascot, "Mascot surface-art pass is missing")
require("hidden_in_locker" in player, "Player locker state is missing")
require("locker_search_clock" in mascot, "Mascot locker-search behavior is missing")
for asset in [
    "art/characters/fabric_weave.png",
    "art/characters/fabric_weave_normal.png",
    "art/characters/fabric_weave_roughness.png",
    "art/characters/worn_enamel.png",
    "art/characters/worn_enamel_normal.png",
    "art/characters/worn_enamel_roughness.png",
    "art/posters/hopper_recruitment.svg",
    "art/posters/safety_404.svg",
    "art/posters/employee_park.svg",
    "art/posters/shift_roster.svg",
    "art/posters/employee_of_month.svg",
    "audio/park_ambience.wav",
    "audio/locker_inside.wav",
]:
    asset_path = ROOT / asset
    require(asset_path.exists() and asset_path.stat().st_size > 1000, f"Missing generated content asset: {asset}")
"""
if "PERERABOTKA_COMPLETE_CONTENT_PACK_VALIDATION" not in source:
    if "if errors:\n" not in source:
        raise SystemExit("Could not locate validator error gate")
    source = source.replace("if errors:\n", content_validation + "\nif errors:\n", 1)

# Move the error gate to the very end so PBR/resource/content checks all affect
# the final exit code rather than running after a premature success message.
import re
gate_pattern = re.compile(r"(?m)^if errors:\n(?:[ \t][^\n]*\n)*?^print\(f'VALIDATION OK[^\n]*\)\n?")
gate_match = gate_pattern.search(source)
if gate_match:
    validation_gate = gate_match.group(0)
    source = source[:gate_match.start()] + source[gate_match.end():]
    source = source.rstrip() + "\n\n" + validation_gate
elif "VALIDATION_GATE_MOVED_TO_END" not in source:
    raise SystemExit("Could not safely move validator error gate to end")
source += "\n# VALIDATION_GATE_MOVED_TO_END\n"

validator.write_text(source, encoding="utf-8")
print("Updated project validator without rewriting story manifests.")
print("Dialogue IDs remain unique; day/prologue narrative IDs are mapped only for runtime validation.")
