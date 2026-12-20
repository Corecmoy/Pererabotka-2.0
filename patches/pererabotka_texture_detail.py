from pathlib import Path
import sys

root = Path(sys.argv[1])
art = root / "art" / "materials"
art.mkdir(parents=True, exist_ok=True)

maps = {
"rust": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#554d43"/><g fill="#9b5638" opacity=".58"><path d="M0 35 Q70 4 120 48 T240 36 T360 60 T512 30 V90 Q440 110 360 82 T210 100 T0 86Z"/><path d="M0 360 Q90 320 180 370 T340 350 T512 375 V455 Q430 480 340 440 T150 462 T0 440Z"/></g><g fill="#b8794e" opacity=".45"><circle cx="55" cy="130" r="13"/><circle cx="110" cy="160" r="6"/><circle cx="420" cy="125" r="17"/><circle cx="330" cy="410" r="12"/><circle cx="225" cy="270" r="8"/></g><g stroke="#c58b5c" opacity=".35" stroke-width="2"><path d="M20 20 L120 80 M300 120 L370 180 M160 350 L230 420 M400 300 L480 350"/></g></svg>""",
"stained_tile": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#b9b8aa"/><g stroke="#777b74" stroke-width="4" opacity=".65"><path d="M0 0 H512 M0 256 H512 M0 512 H512 M0 0 V512 M256 0 V512 M512 0 V512"/></g><g fill="#77766b" opacity=".20"><ellipse cx="92" cy="110" rx="56" ry="23"/><ellipse cx="375" cy="330" rx="70" ry="32"/><ellipse cx="250" cy="470" rx="35" ry="12"/></g><g fill="#d9d4c2" opacity=".34"><circle cx="210" cy="80" r="22"/><circle cx="430" cy="190" r="18"/><circle cx="80" cy="390" r="26"/></g></svg>""",
"peeling_paint": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#8b897f"/><g fill="#c1bba9" opacity=".62"><path d="M24 50 L110 38 L128 86 L82 112 L30 92Z M230 160 L300 138 L326 194 L276 222 L220 205Z M390 30 L480 42 L466 100 L412 116 L372 78Z M60 320 L130 298 L154 352 L104 390 L48 372Z M320 390 L408 365 L444 422 L390 460 L330 438Z"/></g><g stroke="#4c4e49" opacity=".34" stroke-width="3"><path d="M30 118 L84 104 L120 124 M218 218 L270 230 L322 205 M370 120 L425 130 L470 108 M50 385 L112 404 L158 380 M320 450 L380 468 L440 440"/></g></svg>""",
"grease": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#696d69"/><g fill="#282d2b" opacity=".28"><ellipse cx="100" cy="120" rx="70" ry="26"/><ellipse cx="370" cy="95" rx="46" ry="20"/><ellipse cx="280" cy="310" rx="85" ry="34"/><ellipse cx="80" cy="430" rx="48" ry="22"/></g><g fill="#b3ad98" opacity=".12"><circle cx="50" cy="220" r="26"/><circle cx="440" cy="260" r="32"/><circle cx="190" cy="470" r="18"/></g><g stroke="#222725" opacity=".22" stroke-width="5"><path d="M0 180 Q80 160 150 190 T300 185 T512 175 M0 360 Q100 345 180 370 T360 360 T512 350"/></g></svg>""",
"scratched_metal": """<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512"><rect width="512" height="512" fill="#777e7d"/><g stroke="#d4d7d0" opacity=".45"><path d="M0 42 L512 22 M0 96 L512 76 M0 180 L512 160 M0 288 L512 268 M0 410 L512 390" stroke-width="2"/><path d="M48 0 L18 512 M170 0 L145 512 M390 0 L365 512" stroke-width="1"/></g><g stroke="#303735" opacity=".42"><path d="M32 130 L150 120 M250 230 L400 210 M90 350 L260 338 M330 470 L480 450" stroke-width="3"/></g><g fill="#b75e43" opacity=".30"><circle cx="20" cy="20" r="8"/><circle cx="490" cy="490" r="10"/><circle cx="480" cy="110" r="6"/></g></svg>"""
}
for name, svg in maps.items():
    (art / (name + ".svg")).write_text(svg, encoding="utf-8")

print("Generated five additional aged surface maps.")


# PBR_DETAIL_PASS: subtle tangent-space normal and roughness maps for every finish.
surface_names = ["plaster", "concrete", "steel", "paint", "fabric", "wood", "porcelain",
                 "rust", "stained_tile", "peeling_paint", "grease", "scratched_metal"]
for index, name in enumerate(surface_names):
    # The normal map uses a neutral tangent-space normal with fine directional relief.
    normal_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512">
    <rect width="512" height="512" fill="#8080ff"/>
    <g fill="none" stroke="#8580f4" stroke-width="{2 + index % 3}" opacity=".72">
      <path d="M0 {42 + index * 7} Q120 {30 + index * 7} 240 {45 + index * 7} T512 {38 + index * 7}"/>
      <path d="M{35 + index * 9} 0 L{29 + index * 9} 512"/>
      <path d="M0 {260 + index * 3} L512 {252 + index * 3}"/>
    </g>
    <g fill="#7b86f5" opacity=".55">
      <circle cx="{72 + index * 13}" cy="118" r="{3 + index % 4}"/>
      <circle cx="360" cy="{330 + index * 5}" r="{4 + index % 3}"/>
      <circle cx="220" cy="440" r="3"/>
    </g></svg>'''
    rough_value = 150 if name in ("porcelain", "stained_tile") else 205 if name in ("fabric", "plaster", "peeling_paint") else 225
    rough_svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512">
    <rect width="512" height="512" fill="rgb({rough_value},{rough_value},{rough_value})"/>
    <g fill="#777777" opacity=".22">
      <circle cx="58" cy="74" r="12"/><circle cx="220" cy="188" r="8"/>
      <circle cx="402" cy="310" r="15"/><circle cx="130" cy="420" r="10"/>
    </g>
    <g stroke="#eeeeee" opacity=".18" stroke-width="3">
      <path d="M0 128 H512 M0 384 H512"/>
    </g></svg>'''
    (art / f"{name}_normal.svg").write_text(normal_svg, encoding="utf-8")
    (art / f"{name}_roughness.svg").write_text(rough_svg, encoding="utf-8")

game_path = root / "scripts" / "game.gd"
game = game_path.read_text(encoding="utf-8")
game_anchor = "\tif emission != Color.BLACK:"
game_pbr = """\t# PBR_NORMAL_MAPS: pair each finish with subtle relief and roughness detail.
\tvar surface_key = "grease"
\tif metallic >= 0.62:
\t\tsurface_key = "scratched_metal"
\telif rough <= 0.28:
\t\tsurface_key = "stained_tile"
\telif rough >= 0.9 and color.r < 0.72 and color.g < 0.72:
\t\tsurface_key = "rust"
\telif rough >= 0.78:
\t\tsurface_key = "peeling_paint"
\tm.normal_enabled = true
\tm.normal_texture = load("res://art/materials/" + surface_key + "_normal.svg")
\tm.roughness_texture = load("res://art/materials/" + surface_key + "_roughness.svg")
\tm.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
"""
if "PBR_NORMAL_MAPS" not in game:
    if game.count(game_anchor) != 1:
        raise SystemExit("Game material factory anchor is ambiguous; no PBR assignment applied.")
    game = game.replace(game_anchor, game_pbr + game_anchor, 1)
    game_path.write_text(game, encoding="utf-8")

mascot_path = root / "scripts" / "mascot.gd"
mascot = mascot_path.read_text(encoding="utf-8")
mascot_pbr = """\t# PBR_NORMAL_MAPS: cloth, painted shell and metal use distinct relief.
\tvar surface_key = "paint"
\tif metallic >= 0.45:
\t\tsurface_key = "steel"
\telif rough >= 0.58:
\t\tsurface_key = "fabric"
\tm.normal_enabled = true
\tm.normal_texture = load("res://art/materials/" + surface_key + "_normal.svg")
\tm.roughness_texture = load("res://art/materials/" + surface_key + "_roughness.svg")
\tm.roughness_texture_channel = BaseMaterial3D.TEXTURE_CHANNEL_RED
"""
if "PBR_NORMAL_MAPS" not in mascot:
    if mascot.count(game_anchor) != 1:
        raise SystemExit("Mascot material factory anchor is ambiguous; no PBR assignment applied.")
    mascot = mascot.replace(game_anchor, mascot_pbr + game_anchor, 1)
    mascot_path.write_text(mascot, encoding="utf-8")

print("Generated paired normal/roughness maps and assigned them to environment and mascot materials.")
