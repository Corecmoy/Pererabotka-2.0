from pathlib import Path
import math
import random
import struct
import sys
import wave

root = Path(sys.argv[1])
audio = root / "audio"
audio.mkdir(parents=True, exist_ok=True)
RATE = 22050

def save_wav(name, duration, generator):
    count = int(RATE * duration)
    rng = random.Random(404 + sum(ord(ch) for ch in name))
    frames = bytearray()
    for i in range(count):
        t = i / RATE
        sample = max(-1.0, min(1.0, generator(t, duration, rng)))
        frames.extend(struct.pack("<h", int(sample * 32767)))
    with wave.open(str(audio / (name + ".wav")), "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(RATE)
        out.writeframes(frames)

def drip(t, duration, rng):
    env = math.exp(-12.0 * t)
    freq = 920.0 - 480.0 * min(1.0, t / duration)
    return env * (0.55 * math.sin(2 * math.pi * freq * t) + 0.12 * math.sin(2 * math.pi * freq * 2.7 * t))

def rattle(t, duration, rng):
    value = 0.0
    for hit, strength in [(0.02, 0.9), (0.15, 0.65), (0.29, 0.42), (0.58, 0.72), (0.73, 0.34)]:
        local = t - hit
        if local >= 0:
            env = math.exp(-22.0 * local) * strength
            value += env * (0.48 * math.sin(2 * math.pi * 118 * local) + 0.27 * math.sin(2 * math.pi * 243 * local) + 0.12 * math.sin(2 * math.pi * 417 * local))
            value += env * rng.uniform(-0.15, 0.15)
    return value

def crt(t, duration, rng):
    fade = min(1.0, t * 20.0) * min(1.0, (duration - t) * 8.0)
    pulse = 0.72 + 0.28 * math.sin(2 * math.pi * 7.0 * t)
    sweep = 680.0 + 420.0 * t / duration
    crackle = rng.uniform(-0.09, 0.09) if rng.random() < 0.045 else 0.0
    return fade * pulse * (0.28 * math.sin(2 * math.pi * 58 * t) + 0.20 * math.sin(2 * math.pi * sweep * t)) + crackle

def room_hum(t, duration, rng):
    slow = 0.62 + 0.20 * math.sin(2 * math.pi * 0.22 * t)
    buzz = 0.06 * math.sin(2 * math.pi * 50 * t) + 0.035 * math.sin(2 * math.pi * 100 * t)
    noise = rng.uniform(-0.025, 0.025)
    return slow * (0.19 * math.sin(2 * math.pi * 41 * t) + 0.12 * math.sin(2 * math.pi * 57 * t) + 0.07 * math.sin(2 * math.pi * 83 * t)) + buzz + noise

save_wav("restroom_drip", 0.42, drip)
save_wav("door_rattle", 0.95, rattle)
save_wav("crt_tone", 0.72, crt)
save_wav("room404_hum", 6.0, room_hum)

p = root / "scripts/game.gd"
s = p.read_text(encoding="utf-8")
s = s.replace('''var ambient_clock := 0.0
var flicker_lights''','''var ambient_clock := 0.0
var restroom_drip_clock := 0.0
var flicker_lights''', 1)
s = s.replace('''\tfor i in range(day_npc_visuals.size()):''','''\tif mode == "night" and player != null and player.global_position.distance_to(Vector3(12, 0, 9.5)) < 4.2:
\t\trestroom_drip_clock += delta
\t\tif restroom_drip_clock >= 11.5:
\t\t\trestroom_drip_clock = 0.0
\t\t\t_play_sfx("restroom_drip")
\telse:
\t\trestroom_drip_clock = 0.0
\tfor i in range(day_npc_visuals.size()):''', 1)
s = s.replace('''for key in ["hum", "static", "knock", "steps", "sting", "power", "alarm", "metal", "whisper", "camera"]:''',
              '''for key in ["hum", "static", "knock", "steps", "sting", "power", "alarm", "metal", "whisper", "camera", "restroom_drip", "door_rattle", "crt_tone", "room404_hum"]:''', 1)
s = s.replace('''func _enter_room_404() -> void:
\tplayer.global_position''','''func _enter_room_404() -> void:
\t_play_sfx("door_rattle")
\tif sfx_streams.has("room404_hum"):
\t\tambient_player.stream = sfx_streams["room404_hum"]
\t\tambient_player.play()
\tplayer.global_position''', 1)
s = s.replace('''\tif action_id == "protocol_terminal":
\t\tif night_number >= 6 and clues.size() >= 4:''','''\tif action_id == "protocol_terminal":
\t\t_play_sfx("crt_tone")
\t\tif night_number >= 6 and clues.size() >= 4:''', 1)
p.write_text(s, encoding="utf-8")
print("Generated four original ambient/effect WAVs and connected restroom, door, CRT and room-404 audio cues.")
