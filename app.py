from flask import Flask, request, render_template
from gtts import gTTS
from moviepy import ImageClip, AudioFileClip
from PIL import Image, ImageDraw, ImageFont
import os
import uuid
import textwrap

app = Flask(__name__)

OUTPUT_DIR = "output"
os.makedirs(OUTPUT_DIR, exist_ok=True)


def create_video(text, language):
    video_id = str(uuid.uuid4())

    audio_path = os.path.join(
        OUTPUT_DIR, f"{video_id}.mp3"
    )

    image_path = os.path.join(
        OUTPUT_DIR, f"{video_id}.png"
    )

    video_path = os.path.join(
        OUTPUT_DIR, f"{video_id}.mp4"
    )

    # Text → Voice
    tts = gTTS(
        text=text,
        lang=language
    )

    tts.save(audio_path)

    # Create video background
    width = 1280
    height = 720

    image = Image.new(
        "RGB",
        (width, height),
        "#111827"
    )

    draw = ImageDraw.Draw(image)

    try:
        font = ImageFont.truetype(
            "arial.ttf",
            48
        )
    except:
        font = ImageFont.load_default()

    lines = textwrap.wrap(
        text,
        width=35
    )

    total_height = len(lines) * 65

    y = (height - total_height) // 2

    for line in lines:

        bbox = draw.textbbox(
            (0, 0),
            line,
            font=font
        )

        text_width = bbox[2] - bbox[0]

        x = (width - text_width) // 2

        draw.text(
            (x, y),
            line,
            fill="white",
            font=font
        )

        y += 65

    image.save(image_path)

    # Audio
    audio = AudioFileClip(audio_path)

    # Image → Video
    video = ImageClip(
        image_path
    ).with_duration(
        audio.duration
    )

    video = video.with_audio(audio)

    video.write_videofile(
        video_path,
        fps=24,
        codec="libx264",
        audio_codec="aac"
    )

    audio.close()
    video.close()

    return os.path.basename(video_path)


@app.route("/", methods=["GET", "POST"])
def home():

    video = None
    error = None

    if request.method == "POST":

        text = request.form.get(
            "text",
            ""
        ).strip()

        language = request.form.get(
            "language",
            "ta"
        )

        if not text:

            error = "Please enter text."

        else:

            try:

                video = create_video(
                    text,
                    language
                )

            except Exception as e:

                error = str(e)

    return render_template(
        "index.html",
        video=video,
        error=error
    )


@app.route("/output/<filename>")
def download_video(filename):

    from flask import send_from_directory

    return send_from_directory(
        OUTPUT_DIR,
        filename
    )


if __name__ == "__main__":

    port = int(
        os.environ.get(
            "PORT",
            5000
        )
    )

    app.run(
        host="0.0.0.0",
        port=port
    )
