
import asyncio
import json
import math
import subprocess
from pathlib import Path

import edge_tts
import httpx
from PIL import Image, ImageDraw, ImageFont, ImageFilter


ROOT = Path(__file__).resolve().parents[2]
ASSETS_DIR = ROOT / "generated_assets"
VIDEOS_DIR = ROOT / "generated_videos"

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "llama3.1:8b"
VOICE = "en-US-GuyNeural"
FPS = 30


def get_font(size: int, bold: bool = False):
    candidates = [
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
    ]

    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)

    return ImageFont.load_default()


def run_ffmpeg(command, timeout=600):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=timeout,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "FFmpeg production error:\n" + result.stderr[-3500:]
        )

    return result


def fallback_scenes(prompt: str):
    topic = prompt.strip().rstrip(".")

    return [
        {
            "title": f"Discover {topic[:55]}",
            "text": "Every great idea begins with a question. Let's explore this topic and understand why it matters.",
            "narration": f"Welcome. Today, we are exploring {topic}. Let's discover the key ideas and what makes this subject important.",
        },
        {
            "title": "The bigger picture",
            "text": "Start with the fundamentals. Understanding the bigger picture makes the details easier to follow.",
            "narration": "First, let's look at the bigger picture. Understanding the fundamentals gives us a strong foundation.",
        },
        {
            "title": "The key ideas",
            "text": "Break the subject into clear ideas, examine how they connect, and focus on what matters most.",
            "narration": "Next, consider the key ideas. Look at how the different parts connect and build on one another.",
        },
        {
            "title": "Real-world impact",
            "text": "Knowledge becomes powerful when we connect it to practical examples and real-world applications.",
            "narration": "This matters because knowledge is most useful when we can apply it to real situations.",
        },
        {
            "title": "The takeaway",
            "text": "Keep learning, ask better questions, and turn what you discover into meaningful action.",
            "narration": "The takeaway is simple. Keep learning, stay curious, and put these ideas into practice. Thanks for watching.",
        },
    ]


async def create_script(prompt: str, style: str, visual_mode: str):
    instruction = f"""
Create a professional YouTube video script.

TOPIC:
{prompt}

VISUAL PRODUCTION MODE:
{visual_mode}

STORYTELLING STYLE:
{style}

Return ONLY valid JSON in this structure:
{{
  "title": "short compelling video title",
  "scenes": [
    {{
      "title": "short scene heading",
      "text": "on-screen explanation, maximum 20 words",
      "narration": "natural spoken narration, approximately 35 to 55 words"
    }}
  ]
}}

Create exactly 5 scenes:
1. A powerful opening hook.
2. Introduce the subject and context.
3. Explain the most important ideas.
4. Show practical examples or implications.
5. Deliver a memorable conclusion.

Make the content informative, accurate, engaging and suitable for a general YouTube audience.
Avoid repeating the same information between scenes.
Do not include markdown or additional commentary.
"""

    try:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(
                OLLAMA_URL,
                json={
                    "model": OLLAMA_MODEL,
                    "prompt": instruction,
                    "stream": False,
                    "format": "json",
                    "options": {
                        "temperature": 0.65,
                        "num_predict": 2400,
                    },
                },
            )

            response.raise_for_status()
            data = json.loads(response.json().get("response", ""))

        scenes = data.get("scenes", [])

        if len(scenes) < 3:
            raise ValueError("The model returned too few scenes.")

        cleaned = []

        for scene in scenes[:5]:
            narration = str(
                scene.get("narration") or scene.get("text") or ""
            ).strip()

            cleaned.append({
                "title": str(scene.get("title", "Explore the topic"))[:90],
                "text": str(scene.get("text", ""))[:240],
                "narration": narration,
            })

        while len(cleaned) < 5:
            cleaned.append(fallback_scenes(prompt)[len(cleaned)])

        title = str(data.get("title") or prompt[:70])[:100]

        return title, cleaned

    except Exception as exc:
        print(f"Script generation fallback: {exc}")
        return prompt[:70], fallback_scenes(prompt)


def wrap_text(draw, text, font, max_width):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def draw_glow(image, center, radius, color):
    glow = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(glow)

    x, y = center

    draw.ellipse(
        (x - radius, y - radius, x + radius, y + radius),
        fill=color,
    )

    glow = glow.filter(ImageFilter.GaussianBlur(radius // 2))
    image.alpha_composite(glow)


def create_scene_image(
    scene,
    index,
    total,
    width,
    height,
    style,
    visual_mode,
    output,
    captions=True,
):
    image = Image.new("RGBA", (width, height), (9, 14, 29, 255))

    palette = {
        "Animated Educational": {
            "background": (12, 24, 43),
            "primary": (57, 210, 190),
            "secondary": (112, 117, 255),
            "accent": (255, 193, 92),
        },
        "Cinematic Documentary": {
            "background": (13, 15, 26),
            "primary": (218, 173, 111),
            "secondary": (95, 119, 164),
            "accent": (237, 228, 208),
        },
    }

    colors = palette.get(
        visual_mode,
        palette["Cinematic Documentary"],
    )

    image = Image.new("RGBA", (width, height), colors["background"] + (255,))

    # Create a subtle background gradient.
    gradient = Image.new("RGBA", (1, height))
    gradient_draw = ImageDraw.Draw(gradient)

    for y in range(height):
        ratio = y / max(height - 1, 1)

        color = tuple(
            int(colors["background"][channel] * (1 - ratio * 0.38))
            for channel in range(3)
        )

        gradient_draw.line((0, y, 1, y), fill=color + (255,))

    gradient = gradient.resize((width, height))
    image.alpha_composite(gradient)

    # Soft background light.
    draw_glow(
        image,
        (int(width * 0.82), int(height * 0.22)),
        int(min(width, height) * 0.25),
        colors["secondary"] + (80,),
    )

    draw_glow(
        image,
        (int(width * 0.12), int(height * 0.85)),
        int(min(width, height) * 0.20),
        colors["primary"] + (55,),
    )

    draw = ImageDraw.Draw(image, "RGBA")

    margin = int(width * 0.085)

    small_font = get_font(max(18, int(width * 0.018)), True)
    title_font = get_font(max(42, int(width * 0.057)), True)
    body_font = get_font(max(24, int(width * 0.026)))

    # Decorative geometry differs by production mode.
    if visual_mode == "Animated Educational":
        for number in range(5):
            radius = int(min(width, height) * (0.045 + number * 0.025))
            x = int(width * 0.78)
            y = int(height * 0.36)

            draw.ellipse(
                (x - radius, y - radius, x + radius, y + radius),
                outline=colors["primary"] + (65,),
                width=max(2, int(width * 0.002)),
            )

        draw.rounded_rectangle(
            (
                int(width * 0.67),
                int(height * 0.58),
                int(width * 0.90),
                int(height * 0.64),
            ),
            radius=20,
            fill=colors["primary"] + (35,),
        )

        draw.rounded_rectangle(
            (
                int(width * 0.73),
                int(height * 0.68),
                int(width * 0.94),
                int(height * 0.73),
            ),
            radius=20,
            fill=colors["secondary"] + (55,),
        )

    else:
        draw.rectangle(
            (
                int(width * 0.67),
                int(height * 0.15),
                int(width * 0.675),
                int(height * 0.78),
            ),
            fill=colors["primary"] + (130,),
        )

        draw.polygon(
            [
                (int(width * 0.70), int(height * 0.18)),
                (int(width * 0.95), int(height * 0.27)),
                (int(width * 0.89), int(height * 0.68)),
                (int(width * 0.70), int(height * 0.59)),
            ],
            fill=colors["secondary"] + (32,),
        )

    # Production label.
    label = (
        "ANIMATED EXPLAINER"
        if visual_mode == "Animated Educational"
        else "CINEMATIC DOCUMENTARY"
    )

    draw.rounded_rectangle(
        (
            margin,
            int(height * 0.105),
            margin + int(width * 0.34),
            int(height * 0.16),
        ),
        radius=16,
        fill=(255, 255, 255, 17),
        outline=(255, 255, 255, 40),
    )

    draw.text(
        (margin + 14, int(height * 0.115)),
        label,
        font=small_font,
        fill=colors["primary"] + (255,),
    )

    # Scene number.
    draw.text(
        (int(width * 0.86), int(height * 0.11)),
        f"{index + 1:02d} / {total:02d}",
        font=small_font,
        fill=(220, 225, 240, 190),
    )

    # Main scene heading.
    title_lines = wrap_text(
        draw,
        scene["title"],
        title_font,
        int(width * 0.76),
    )

    y = int(height * 0.28)

    for line in title_lines[:3]:
        draw.text(
            (margin, y),
            line,
            font=title_font,
            fill=(255, 255, 255, 255),
            stroke_width=1,
            stroke_fill=(0, 0, 0, 60),
        )

        y += int(title_font.size * 1.22)

    # Explanatory text.
    y += int(height * 0.035)

    body_lines = wrap_text(
        draw,
        scene["text"],
        body_font,
        int(width * 0.73),
    )

    for line in body_lines[:4]:
        draw.text(
            (margin, y),
            line,
            font=body_font,
            fill=(212, 221, 237, 255),
        )

        y += int(body_font.size * 1.5)

    # Optional on-screen subtitle-style emphasis.
    if captions:
        caption_y = int(height * 0.79)
        caption_width = int(width * 0.80)

        draw.rounded_rectangle(
            (
                margin,
                caption_y - 13,
                margin + caption_width,
                caption_y + int(height * 0.07),
            ),
            radius=12,
            fill=(0, 0, 0, 105),
        )

        caption_lines = wrap_text(
            draw,
            scene["text"],
            get_font(max(17, int(width * 0.018)), True),
            caption_width - 30,
        )

        for line_index, line in enumerate(caption_lines[:2]):
            draw.text(
                (margin + 15, caption_y + line_index * 28),
                line,
                font=get_font(max(17, int(width * 0.018)), True),
                fill=(255, 255, 255, 245),
            )

    # Animated-style progress indicator.
    bar_y = int(height * 0.92)
    bar_width = int(width * 0.83)

    draw.rounded_rectangle(
        (margin, bar_y, margin + bar_width, bar_y + 7),
        radius=4,
        fill=(255, 255, 255, 38),
    )

    draw.rounded_rectangle(
        (
            margin,
            bar_y,
            margin + int(bar_width * (index + 1) / total),
            bar_y + 7,
        ),
        radius=4,
        fill=colors["primary"] + (255,),
    )

    image.convert("RGB").save(output, quality=95)


async def create_narration(text: str, output: Path):
    communicate = edge_tts.Communicate(
        text,
        VOICE,
        rate="+0%",
        volume="+0%",
    )

    await communicate.save(str(output))


def generate_ambient_music(output: Path, duration: int):
    # Original synthesized ambient background bed.
    expression = (
        "0.12*sin(2*PI*110*t)"
        "+0.08*sin(2*PI*164.81*t)"
        "+0.06*sin(2*PI*220*t)"
    )

    command = [
        "ffmpeg", "-y",
        "-f", "lavfi",
        "-i", f"aevalsrc={expression}:s=44100:d={duration}",
        "-af", "lowpass=f=700,volume=0.12,afade=t=in:st=0:d=2",
        "-c:a", "libmp3lame",
        "-b:a", "128k",
        str(output),
    ]

    run_ffmpeg(command, timeout=120)


def render_scene_clip(
    image_path,
    output_path,
    duration,
    width,
    height,
    index,
    quality,
):
    frames = max(1, int(duration * FPS))

    # Gentle Ken Burns movement.
    if index % 2 == 0:
        zoom = "min(zoom+0.0007,1.08)"
    else:
        zoom = "max(zoom-0.0007,1.0)"

    fade_out_start = max(0, duration - 0.45)

    video_filter = (
        f"scale={width}:{height}:force_original_aspect_ratio=increase,"
        f"crop={width}:{height},"
        f"zoompan=z='{zoom}':"
        f"x='iw/2-(iw/zoom/2)':"
        f"y='ih/2-(ih/zoom/2)':"
        f"d={frames}:s={width}x{height}:fps={FPS},"
        f"fade=t=in:st=0:d=0.35,"
        f"fade=t=out:st={fade_out_start}:d=0.45,"
        "format=yuv420p"
    )

    preset = "ultrafast" if quality == "1080p" else "veryfast"

    command = [
        "ffmpeg", "-y",
        "-loop", "1",
        "-i", str(image_path),
        "-t", str(duration),
        "-vf", video_filter,
        "-an",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", "22",
        "-r", str(FPS),
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(output_path),
    ]

    run_ffmpeg(command, timeout=max(180, duration * 20))


def render_video(
    images,
    audio_path,
    output_path,
    duration,
    width,
    height,
    job_assets,
    request,
):
    scene_duration = duration / len(images)
    clips = []

    quality = getattr(request, "quality", "720p")
    music_enabled = getattr(request, "background_music", False)
    music_volume = float(getattr(request, "music_volume", 15)) / 100

    for index, image_path in enumerate(images):
        clip_path = job_assets / f"clip_{index + 1:02d}.mp4"

        render_scene_clip(
            image_path,
            clip_path,
            scene_duration,
            width,
            height,
            index,
            quality,
        )

        clips.append(clip_path)

    concat_file = job_assets / "clips.txt"

    with concat_file.open("w", encoding="utf-8") as file:
        for clip in clips:
            safe_path = str(clip.resolve()).replace("\\", "/")
            file.write(f"file '{safe_path}'\n")

    combined_video = job_assets / "combined_video.mp4"

    run_ffmpeg([
        "ffmpeg", "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", str(concat_file),
        "-c", "copy",
        str(combined_video),
    ])

    final_audio = audio_path
    music_path = job_assets / "ambient_music.mp3"

    if music_enabled:
        generate_ambient_music(music_path, duration)
        final_audio = music_path

        # Mix narration and original synthesized ambient background.
        mixed_audio = job_assets / "mixed_audio.m4a"

        volume = max(0.0, min(music_volume, 0.5))

        run_ffmpeg([
            "ffmpeg", "-y",
            "-i", str(audio_path),
            "-i", str(music_path),
            "-filter_complex",
            f"[0:a]volume=1.0[narration];"
            f"[1:a]volume={volume}[music];"
            "[narration][music]amix=inputs=2:duration=longest:dropout_transition=2[a]",
            "-map", "[a]",
            "-t", str(duration),
            "-c:a", "aac",
            "-b:a", "160k",
            str(mixed_audio),
        ])

        final_audio = mixed_audio

    command = [
        "ffmpeg", "-y",
        "-i", str(combined_video),
        "-i", str(final_audio),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-t", str(duration),
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "160k",
        "-movflags", "+faststart",
        str(output_path),
    ]

    run_ffmpeg(command, timeout=max(300, duration * 20))

    concat_file.unlink(missing_ok=True)

    if not output_path.exists() or output_path.stat().st_size == 0:
        raise RuntimeError("The final MP4 video could not be created.")


async def generate_video(job_id, request, update_progress):
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    VIDEOS_DIR.mkdir(parents=True, exist_ok=True)

    job_assets = ASSETS_DIR / job_id
    job_assets.mkdir(parents=True, exist_ok=True)

    visual_mode = getattr(
        request,
        "visual_mode",
        "Cinematic Documentary",
    )

    style = getattr(request, "style", "Cinematic")
    captions = getattr(request, "captions", True)

    quality = getattr(request, "quality", "720p")

    if quality == "1080p":
        width, height = (
            (1080, 1920)
            if request.aspect_ratio == "9:16"
            else (1920, 1080)
        )
    else:
        width, height = (
            (720, 1280)
            if request.aspect_ratio == "9:16"
            else (1280, 720)
        )

    await update_progress(5, "Planning your video production")

    title, scenes = await create_script(
        request.prompt,
        style,
        visual_mode,
    )

    await update_progress(20, "Creating professional visual scenes")

    images = []

    for index, scene in enumerate(scenes):
        image_path = job_assets / f"scene_{index + 1:02d}.jpg"

        create_scene_image(
            scene,
            index,
            len(scenes),
            width,
            height,
            style,
            visual_mode,
            image_path,
            captions,
        )

        images.append(image_path)

        progress = 20 + int(((index + 1) / len(scenes)) * 20)

        await update_progress(
            progress,
            f"Designing visual scene {index + 1} of {len(scenes)}",
        )

    narration_text = " ".join(
        scene["narration"] for scene in scenes
    )

    audio_path = job_assets / "narration.mp3"

    await update_progress(45, "Generating professional narration")

    try:
        await create_narration(narration_text, audio_path)

        if not audio_path.exists() or audio_path.stat().st_size == 0:
            raise RuntimeError("Narration audio is empty.")

    except Exception as exc:
        print(f"Narration service unavailable: {exc}")

        audio_path = job_assets / "silence.wav"

        run_ffmpeg([
            "ffmpeg", "-y",
            "-f", "lavfi",
            "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
            "-t", str(request.duration),
            str(audio_path),
        ], timeout=60)

    await update_progress(55, "Animating scenes and applying camera movement")

    output_path = VIDEOS_DIR / f"{job_id}.mp4"

    await update_progress(65, "Rendering your professional video")

    await asyncio.to_thread(
        render_video,
        images,
        audio_path,
        output_path,
        request.duration,
        width,
        height,
        job_assets,
        request,
    )

    await update_progress(100, "Your professional video is ready")

    return {
        "title": title,
        "video_url": f"/videos/{job_id}.mp4",
        "filename": output_path.name,
        "scenes": scenes,
        "visual_mode": visual_mode,
        "quality": quality,
        "aspect_ratio": request.aspect_ratio,
    }
