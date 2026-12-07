#!/usr/bin/env python3
"""Build the Astral Age pilot video and its keyframe sheet.

The four scene paintings in assets/ were generated for this entry.
This program grades and crops them into eight shots, draws the title
cards and sigil overlays, synthesises an original synth-pad score,
renders video.mp4 with ffmpeg, then makes keyframes.jpg with the
exact sampling commands the competition rules prescribe.
"""

import math
import os
import random
import struct
import subprocess
import wave

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
BUILD = os.path.join(ROOT, "build")
W, H = 1080, 1920
SHOT_SECONDS = 6
FPS = 30
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"

# (asset, crop box as fractions, caption, caption size, grade)
SHOTS = [
    ("scene1-traveller.webp", (0.0, 0.0, 1.0, 1.0), "ASTRAL AGE", 118, 1.06),
    ("scene2-gate.webp", (0.0, 0.0, 1.0, 1.0), "THE GATE REMEMBERS", 62, 1.03),
    ("scene3-oracle.webp", (0.0, 0.0, 1.0, 1.0), "THE ORACLE WAKES", 62, 1.04),
    ("scene4-temple.webp", (0.0, 0.0, 1.0, 1.0), "THE STAR TEMPLE", 62, 1.05),
    ("scene1-traveller.webp", (0.02, 0.02, 0.86, 0.62), "ONE MINUTE OF STAR MAGIC", 54, 1.10),
    ("scene2-gate.webp", (0.08, 0.03, 0.94, 0.66), "OPEN THE RING", 72, 1.09),
    ("scene3-oracle.webp", (0.0, 0.14, 0.88, 0.78), "A NEW AGE BEGINS", 62, 1.08),
    ("scene1-traveller.webp", (0.0, 0.0, 1.0, 1.0), "ASTRAL AGE", 132, 1.07),
]


def load_crop(name, box):
    img = Image.open(os.path.join(ASSETS, name)).convert("RGB")
    iw, ih = img.size
    crop = img.crop(
        (int(box[0] * iw), int(box[1] * ih), int(box[2] * iw), int(box[3] * ih))
    )
    # Cover-fill the 1080x1920 frame without distorting the painting.
    scale = max(W / crop.width, H / crop.height)
    resized = crop.resize(
        (round(crop.width * scale), round(crop.height * scale)), Image.LANCZOS
    )
    left = (resized.width - W) // 2
    top = (resized.height - H) // 2
    return resized.crop((left, top, left + W, top + H))


def add_vignette(img):
    overlay = Image.new("L", (W, H), 0)
    draw = ImageDraw.Draw(overlay)
    draw.ellipse((-W * 0.35, -H * 0.18, W * 1.35, H * 1.18), fill=255)
    overlay = overlay.filter(ImageFilter.GaussianBlur(180))
    dark = ImageEnhance.Brightness(img).enhance(0.72)
    return Image.composite(img, dark, overlay)


def add_sparkles(img, seed):
    rng = random.Random(seed)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    for _ in range(90):
        x, y = rng.uniform(0, W), rng.uniform(0, H * 0.85)
        r = rng.uniform(1.2, 4.2)
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 226, 150, 190))
        if rng.random() < 0.25:
            draw.line((x - r * 4, y, x + r * 4, y), fill=(255, 226, 150, 120), width=2)
            draw.line((x, y - r * 4, x, y + r * 4), fill=(255, 226, 150, 120), width=2)
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def draw_sigil(img, cx, cy, radius, alpha=150):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    gold = (255, 214, 110, alpha)
    for frac in (1.0, 0.82, 0.55):
        r = radius * frac
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), outline=gold, width=4)
    points = []
    for i in range(5):
        ang = -math.pi / 2 + i * 4 * math.pi / 5
        points.append((cx + radius * 0.82 * math.cos(ang), cy + radius * 0.82 * math.sin(ang)))
    draw.line(points + [points[0]], fill=gold, width=3)
    for i in range(12):
        ang = i * math.pi / 6
        x1 = cx + radius * 0.9 * math.cos(ang)
        y1 = cy + radius * 0.9 * math.sin(ang)
        x2 = cx + radius * 1.0 * math.cos(ang)
        y2 = cy + radius * 1.0 * math.sin(ang)
        draw.line((x1, y1, x2, y2), fill=gold, width=4)
    layer = layer.filter(ImageFilter.GaussianBlur(1.2))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def chrome_text(img, text, y, size, subtitle=None):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    # Letter-spaced title, centred, with a soft dark halo for legibility.
    # Shrink until the whole line fits inside the frame with margin.
    while size > 24:
        font = ImageFont.truetype(FONT_SERIF, size)
        spacing = max(4, size // 9)
        widths = [draw.textlength(ch, font=font) for ch in text]
        total = sum(widths) + spacing * (len(text) - 1)
        if total <= W - 110:
            break
        size -= 4
    x = (W - total) / 2
    for ch, wch in zip(text, widths):
        for dx, dy in ((3, 3), (-3, 3), (3, -3), (-3, -3), (0, 4)):
            draw.text((x + dx, y + dy), ch, font=font, fill=(8, 4, 32, 220))
        draw.text((x, y), ch, font=font, fill=(255, 238, 190, 255))
        x += wch + spacing
    # Thin gold rule under the title.
    rule_y = y + size + 26
    draw.line(((W - total) / 2, rule_y, (W + total) / 2, rule_y),
              fill=(255, 214, 110, 230), width=4)
    if subtitle:
        sub_font = ImageFont.truetype(FONT_BOLD, 40)
        sw = draw.textlength(subtitle, font=sub_font)
        draw.text(((W - sw) / 2 + 2, rule_y + 24), subtitle,
                  font=sub_font, fill=(8, 4, 32, 220))
        draw.text(((W - sw) / 2, rule_y + 22), subtitle,
                  font=sub_font, fill=(190, 240, 255, 255))
    return Image.alpha_composite(img.convert("RGBA"), layer).convert("RGB")


def make_shots():
    os.makedirs(BUILD, exist_ok=True)
    paths = []
    for i, (name, box, caption, size, grade) in enumerate(SHOTS):
        img = load_crop(name, box)
        img = ImageEnhance.Color(img).enhance(grade)
        img = ImageEnhance.Contrast(img).enhance(1.04)
        img = add_vignette(img)
        img = add_sparkles(img, seed=1000 + i)
        if i in (4, 5):
            img = draw_sigil(img, W // 2, int(H * 0.34), 300)
        if i == 0:
            img = chrome_text(img, caption, int(H * 0.80), size,
                              subtitle="EPISODE ONE")
        elif i == len(SHOTS) - 1:
            img = chrome_text(img, caption, int(H * 0.78), size,
                              subtitle="THE PILOT")
        else:
            img = chrome_text(img, caption, int(H * 0.86), size)
        path = os.path.join(BUILD, f"shot-{i}.png")
        img.save(path)
        paths.append(path)
        print("shot", i, path)
    return paths


def synth_score(path, seconds):
    """Original synth-pad score: slow chords plus sparse bell arpeggio."""
    rate = 44100
    chords = [
        [220.00, 261.63, 329.63, 440.00],   # A minor
        [174.61, 220.00, 261.63, 349.23],   # F major
        [196.00, 246.94, 293.66, 392.00],   # G major
        [164.81, 220.00, 261.63, 329.63],   # A minor colour
    ]
    bell_notes = [880.00, 1046.50, 1318.51, 1567.98, 1318.51, 1046.50]
    frames = []
    total = int(rate * seconds)
    chord_len = seconds / len(chords) / 2
    for n in range(total):
        t = n / rate
        chord = chords[int(t / chord_len) % len(chords)]
        local = (t % chord_len) / chord_len
        env = min(1.0, local * 6) * min(1.0, (1 - local) * 6 + 0.25)
        sample = 0.0
        for j, freq in enumerate(chord):
            sample += 0.16 * math.sin(2 * math.pi * freq * t + j)
            sample += 0.05 * math.sin(2 * math.pi * freq * 2 * t)
        sample *= env
        # One bell every two seconds, decaying like a struck crystal.
        bell_t = t % 2.0
        bell_freq = bell_notes[int(t / 2) % len(bell_notes)]
        sample += 0.12 * math.exp(-bell_t * 2.4) * math.sin(2 * math.pi * bell_freq * t)
        sample += 0.04 * math.exp(-bell_t * 3.2) * math.sin(2 * math.pi * bell_freq * 2 * t)
        fade = min(1.0, t / 1.5, (seconds - t) / 2.5)
        value = int(max(-1.0, min(1.0, sample * fade)) * 32767)
        frames.append(struct.pack("<hh", value, value))
    with wave.open(path, "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"".join(frames))
    print("score", path)


def render_video(shots, score):
    segments = []
    for i, shot in enumerate(shots):
        seg = os.path.join(BUILD, f"seg-{i}.mp4")
        # Centre the zoom crop, or titles at the frame edge get cut.
        centre = ":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
        zoom = "zoompan=z='min(zoom+0.0009,1.16)'%s:d=%d:s=%dx%d:fps=%d" % (
            centre, SHOT_SECONDS * FPS, W, H, FPS)
        if i % 2 == 1:
            zoom = "zoompan=z='if(eq(on,1),1.16,max(zoom-0.0009,1.0))'%s:d=%d:s=%dx%d:fps=%d" % (
                centre, SHOT_SECONDS * FPS, W, H, FPS)
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-loop", "1", "-i", shot,
             "-vf", zoom + ",format=yuv420p", "-t", str(SHOT_SECONDS),
             "-c:v", "libx264", "-preset", "medium", "-crf", "19", seg],
            check=True)
        segments.append(seg)
    list_path = os.path.join(BUILD, "segments.txt")
    with open(list_path, "w") as fh:
        for seg in segments:
            fh.write(f"file '{seg}'\n")
    video = os.path.join(ROOT, "video.mp4")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
         "-i", list_path, "-i", score,
         "-vf", "fade=t=in:st=0:d=0.8,fade=t=out:st=46.4:d=1.6",
         "-c:v", "libx264", "-preset", "medium", "-crf", "19",
         "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-movflags", "+faststart", video],
        check=True)
    print("video", video)
    return video


def make_keyframes(video):
    """The exact sheet commands from the competition rules."""
    duration = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", video]).decode().strip())
    stills = []
    for i in range(8):
        t = (i + 0.5) * duration / 8
        still = os.path.join(BUILD, f"still-{i}.png")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video,
             "-frames:v", "1", "-vf",
             "scale=248:441:force_original_aspect_ratio=decrease,"
             "pad=248:441:(ow-iw)/2:(oh-ih)/2:black", still],
            check=True)
        stills.append(still)
    sheet = os.path.join(ROOT, "keyframes.jpg")
    subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i",
         os.path.join(BUILD, "still-%d.png"),
         "-vf", "tile=4x2:padding=4:color=black", "-frames:v", "1",
         "-q:v", "3", sheet],
        check=True)
    print("keyframes", sheet, os.path.getsize(sheet), "bytes")
    return sheet


def main():
    shots = make_shots()
    score = os.path.join(BUILD, "score.wav")
    synth_score(score, SHOT_SECONDS * len(SHOTS))
    video = render_video(shots, score)
    make_keyframes(video)


if __name__ == "__main__":
    main()
