#!/usr/bin/env python3
"""Apply the optional PERERABOTKA character art pass to an extracted Godot project.
This patch is intentionally not wired into the Android workflow yet.
"""
from pathlib import Path
import math, struct, zlib, sys


def png(path: Path, w: int, h: int, pixel):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w):
            raw.extend(pixel(x, y))
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b'')
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def noise(x, y):
    a = math.sin(2*math.pi*x/8.0) * math.cos(2*math.pi*y/8.0)
    b = math.sin(2*math.pi*(x+y)/32.0)
    c = math.cos(2*math.pi*(x-y)/64.0)
    return 0.52*a + 0.28*b + 0.20*c


def make_maps(root: Path):
    out = root / 'art/characters'
    n = 256
    def fabric(x,y):
        v = noise(x,y)
        wear = max(0.0, math.sin((x*0.19)+(y*0.07))) * 7
        return (max(0,min(255,int(91+v*13+wear))), max(0,min(255,int(79+v*11+wear))), max(0,min(255,int(65+v*9+wear))))
    def fabric_normal(x,y):
        dx = noise(x+1,y)-noise(x-1,y); dy = noise(x,y+1)-noise(x,y-1)
        return (max(0,min(255,int(128-dx*95))), max(0,min(255,int(128-dy*95))), 250)
    def fabric_rough(x,y):
        q=int(210+noise(x,y)*22)
        return (q,q,q)
    def enamel(x,y):
        v=noise(x*0.5,y*0.5); scratch=1 if ((x*13+y*7)%97)<2 else 0
        return (max(0,min(255,int(65+v*5-scratch*22))), max(0,min(255,int(70+v*5-scratch*22))), max(0,min(255,int(68+v*5-scratch*22))))
    def enamel_normal(x,y):
        v=noise(x,y); return (int(128+v*8),int(128-v*8),250)
    def enamel_rough(x,y):
        return (int(155+abs(noise(x,y))*30),)*3
    for name, fn in [('fabric_weave.png',fabric),('fabric_weave_normal.png',fabric_normal),('fabric_weave_roughness.png',fabric_rough),('worn_enamel.png',enamel),('worn_enamel_normal.png',enamel_normal),('worn_enamel_roughness.png',enamel_rough)]:
        png(out/name,n,n,fn)


def apply(root: Path):
    mascot = root / 'scripts/mascot.gd'
    if not mascot.exists(): raise SystemExit('scripts/mascot.gd not found')
    source = mascot.read_text(encoding='utf-8')
    if '# CHARACTER_ART_PASS_V1' in source:
        print('Character art pass already present; no changes made.'); return
    replacements = {
      'load("res://art/materials/fabric.png")':'load("res://art/characters/fabric_weave.png")',
      'load("res://art/materials/paint.png")':'load("res://art/characters/worn_enamel.png")',
      'load("res://art/materials/fabric_normal.png")':'load("res://art/characters/fabric_weave_normal.png")',
      'load("res://art/materials/fabric_roughness.png")':'load("res://art/characters/fabric_weave_roughness.png")',
      'load("res://art/materials/paint_normal.png")':'load("res://art/characters/worn_enamel_normal.png")',
      'load("res://art/materials/paint_roughness.png")':'load("res://art/characters/worn_enamel_roughness.png")'}
    for old,new in replacements.items(): source=source.replace(old,new)
    old_surface = 'm.normal_enabled = true\n\tm.normal_texture = load("res://art/materials/" + surface_key + "_normal.png")\n\tm.roughness_texture = load("res://art/materials/" + surface_key + "_roughness.png")'
    new_surface = 'm.normal_enabled = true\n\tvar art_surface_key = "fabric_weave" if surface_key == "fabric" else ("worn_enamel" if surface_key == "paint" else "steel")\n\tvar art_surface_root = "res://art/characters/" if surface_key in ["fabric", "paint"] else "res://art/materials/"\n\tm.normal_texture = load(art_surface_root + art_surface_key + "_normal.png")\n\tm.roughness_texture = load(art_surface_root + art_surface_key + "_roughness.png")'
    if old_surface in source:
        source = source.replace(old_surface, new_surface, 1)
    else:
        raise SystemExit("Could not locate mascot PBR material loading block")
    if 'var art_secondary_nodes:' not in source:
        source=source.replace('var ai_step_clock := 0.0','var ai_step_clock := 0.0\nvar art_secondary_nodes: Array[Node3D] = []\nvar art_secondary_phase: Array[float] = []')
    block='''\n\t_build_art_surface_details()\n\nfunc _build_art_surface_details() -> void:\n\t# CHARACTER_ART_PASS_V1: layered seams, fasteners and moving costume details.\n\tvar stitch_mat := _mat(Color("b5a58b"), 0.96)\n\tvar metal_mat := _mat(Color("77766f"), 0.34, 0.78)\n\tfor side in [-1.0, 1.0]:\n\t\tfor i in range(5):\n\t\t\tvar stitch := BoxMesh.new()\n\t\t\tstitch.size = Vector3(0.045, 0.014, 0.014)\n\t\t\tvar stitch_node := _part(root_visual, stitch, Vector3(side * (0.34 if mascot_id == "Hopper" else 0.29), 0.82 + float(i) * 0.12, -0.39), stitch_mat)\n\t\t\tstitch_node.rotation.z = side * -0.08\n\t\tvar rivet := SphereMesh.new()\n\t\trivet.radius = 0.035\n\t\t_part(root_visual, rivet, Vector3(side * 0.40, 1.36, -0.39), metal_mat)\n\tif mascot_id == "Ping":\n\t\tfor i in range(3):\n\t\t\tvar dial := CylinderMesh.new()\n\t\t\tdial.top_radius = 0.055\n\t\t\tdial.bottom_radius = 0.055\n\t\t\tdial.height = 0.025\n\t\t\tvar dial_node := _part(root_visual, dial, Vector3(-0.25 + float(i) * 0.25, 0.72, -0.36), metal_mat)\n\t\t\tdial_node.rotation.x = PI * 0.5\n\telif mascot_id == "Madam Saldo":\n\t\tfor i in range(4):\n\t\t\tvar feather_tip := SphereMesh.new()\n\t\t\tfeather_tip.radius = 0.055\n\t\t\tvar tip_node := _part(root_visual, feather_tip, Vector3(-0.18 + float(i) * 0.12, 2.70 + (i % 2) * 0.04, -0.16), stitch_mat)\n\t\t\tart_secondary_nodes.append(tip_node)\n\t\t\tart_secondary_phase.append(float(i) * 1.3)\n\nfunc _process(delta: float) -> void:'''
    if '\nfunc _process(delta: float) -> void:' not in source: raise SystemExit('Could not find _process insertion point')
    source=source.replace('\nfunc _process(delta: float) -> void:',block,1)
    target='\t\tif tail_node:\n\t\t\tvar tail_speed := 5.2 if mascot_id == "Miss Murr" else 2.8\n\t\t\ttail_node.rotation.y = sin(anim_clock * tail_speed) * (0.48 if moving else 0.32)'
    if target not in source: raise SystemExit('Could not find animation insertion point')
    source=source.replace(target,target+'\n\t\tfor i in art_secondary_nodes.size():\n\t\t\tart_secondary_nodes[i].rotation.z = sin(anim_clock * (2.1 if chasing else 1.15) + art_secondary_phase[i]) * (0.12 if chasing else 0.055)',1)
    mascot.write_text(source,encoding='utf-8')
    make_maps(root)
    print('Applied character surface art pass, generated 6 seamless 256x256 PBR maps.')

if __name__ == '__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: pererabotka_character_art_pass.py PROJECT_DIR')
    apply(Path(sys.argv[1]))
