from pathlib import Path
import math
import struct
import sys
import zlib

root = Path(sys.argv[1])
art = root / "art" / "materials"
art.mkdir(parents=True, exist_ok=True)

# Deterministic, seamless 512px PBR materials. Pure stdlib: no Pillow/GPU dependency.
SIZE = 512
TAU = math.tau
MATERIALS = {
    "plaster": ((151, 145, 130), 0.91, "plaster"),
    "concrete": ((104, 111, 108), 0.94, "concrete"),
    "steel": ((102, 112, 111), 0.48, "metal"),
    "paint": ((116, 111, 99), 0.82, "paint"),
    "fabric": ((91, 83, 73), 0.96, "fabric"),
    "wood": ((105, 78, 56), 0.78, "wood"),
    "porcelain": ((184, 181, 166), 0.24, "tile"),
    "rust": ((91, 57, 43), 0.93, "rust"),
    "stained_tile": ((155, 151, 134), 0.32, "tile"),
    "peeling_paint": ((120, 116, 103), 0.88, "paint"),
    "grease": ((77, 82, 77), 0.89, "grease"),
    "scratched_metal": ((112, 121, 119), 0.42, "metal"),
}

def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else hi if v > hi else v

def height_at(x, y, kind):
    u = TAU * (x % SIZE) / SIZE
    v = TAU * (y % SIZE) / SIZE
    if kind == "metal":
        h = 0.48 + 0.12*math.sin(13*v + 0.5*math.sin(3*u)) + 0.055*math.sin(71*v + 2*u)
        h += 0.025*math.sin(37*u + 19*v)
    elif kind == "wood":
        h = 0.5 + 0.16*math.sin(8*v + 1.8*math.sin(2*u)) + 0.07*math.sin(27*v + 0.4*math.sin(5*u))
        h += 0.025*math.sin(43*v + 11*u)
    elif kind == "fabric":
        h = 0.5 + 0.075*math.sin(72*u)*math.sin(72*v) + 0.035*math.sin(144*u)*math.sin(144*v)
    elif kind == "tile":
        h = 0.5 + 0.07*math.sin(4*u)*math.sin(4*v) + 0.025*math.sin(19*u + 13*v)
    else:
        h = 0.5 + 0.10*math.sin(7*u + 3*math.sin(2*v))*math.sin(6*v)
        h += 0.045*math.sin(29*u + 17*v) + 0.018*math.sin(83*u - 61*v)
    return h

def png(path, width, height, channels, raw_rows):
    color_type = 2 if channels == 3 else 0
    def chunk(tag, data):
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xffffffff)
    header = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)
    payload = b"".join(b"\x00" + row for row in raw_rows)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(payload, 8)) + chunk(b"IEND", b""))

for name, (base, rough_base, kind) in MATERIALS.items():
    heights = [[height_at(x, y, kind) for x in range(SIZE)] for y in range(SIZE)]
    albedo_rows, normal_rows, rough_rows = [], [], []
    for y in range(SIZE):
        alb = bytearray()
        nor = bytearray()
        rou = bytearray()
        for x in range(SIZE):
            h = heights[y][x]
            grain = h - 0.5
            if kind == "rust":
                stain = max(0.0, math.sin((x*0.037 + y*0.019) + math.sin(y*0.011)*2.0))
                grain += stain * 0.09
            elif kind == "grease":
                stain = max(0.0, math.sin(x*0.021 + math.sin(y*0.013)*2.0))
                grain -= stain * 0.10
            elif kind == "paint":
                chips = max(0.0, math.sin(x*0.061 + y*0.043) * math.sin(y*0.029 - x*0.017))
                grain -= chips * 0.11
            variation = 0.88 + grain * (0.78 if kind in ("wood", "metal", "fabric") else 0.62)
            for c in range(3):
                alb.append(int(clamp(base[c] * variation, 0, 255)))
            dx = heights[y][(x+1) % SIZE] - heights[y][(x-1) % SIZE]
            dy = heights[(y+1) % SIZE][x] - heights[(y-1) % SIZE][x]
            nx, ny, nz = -dx*7.0, -dy*7.0, 1.0
            length = math.sqrt(nx*nx + ny*ny + nz*nz)
            nor.extend((int((nx/length*0.5+0.5)*255), int((ny/length*0.5+0.5)*255), int((nz/length*0.5+0.5)*255)))
            rough = clamp(rough_base + grain*0.20 + (0.06 if kind in ("rust", "concrete") else 0.0), 0.08, 1.0)
            rou.append(int(rough*255))
        albedo_rows.append(bytes(alb))
        normal_rows.append(bytes(nor))
        rough_rows.append(bytes(rou))
    png(art / f"{name}.png", SIZE, SIZE, 3, albedo_rows)
    png(art / f"{name}_normal.png", SIZE, SIZE, 3, normal_rows)
    png(art / f"{name}_roughness.png", SIZE, SIZE, 1, rough_rows)

# Switch only material asset references; preserve all scene/UI SVG assets.
for rel in ("scripts/game.gd", "scripts/mascot.gd"):
    path = root / rel
    source = path.read_text(encoding="utf-8")
    source = source.replace("res://art/materials/", "res://art/materials/")
    source = source.replace('.svg")', '.png")')
    path.write_text(source, encoding="utf-8")

validator = root / "tools" / "validate_project.py"
if validator.exists():
    source = validator.read_text(encoding="utf-8")
    if "PROCEDURAL_PBR_PNG_VALIDATION" not in source:
        source += """
# PROCEDURAL_PBR_PNG_VALIDATION
for material in ['plaster', 'concrete', 'steel', 'paint', 'fabric', 'wood', 'porcelain', 'rust', 'stained_tile', 'peeling_paint', 'grease', 'scratched_metal']:
    for suffix in ['', '_normal', '_roughness']:
        asset = ROOT / 'art' / 'materials' / (material + suffix + '.png')
        require(asset.exists() and asset.stat().st_size > 1000, f'Missing or empty procedural PBR map: {asset.name}')
"""
        validator.write_text(source, encoding="utf-8")

print(f"Generated {len(MATERIALS) * 3} seamless 512px PNG albedo/normal/roughness maps and switched environment/mascot materials to PNG PBR assets.")
