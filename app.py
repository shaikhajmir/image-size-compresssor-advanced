from flask import (
    Flask,
    render_template,
    request,
    send_file,
    redirect,
    flash,
)
from werkzeug.utils import secure_filename
from PIL import Image, ImageFilter
import io
import os

app = Flask(__name__)
app.secret_key = "change-this-secret-key"  # needed for flash messages


def _resolve_format(requested_format: str, original_format: str | None):
    """
    Decide final Pillow format string and extension + mimetype.
    """
    requested_format = (requested_format or "").lower()
    fmt = "JPEG"

    if requested_format == "original" and original_format:
        fmt = original_format.upper()
    elif requested_format == "webp":
        fmt = "WEBP"
    else:
        fmt = "JPEG"

    # Map to extension & mimetype
    ext_map = {
        "JPEG": "jpg",
        "JPG": "jpg",
        "WEBP": "webp",
        "PNG": "png",
    }
    mime_map = {
        "JPEG": "image/jpeg",
        "JPG": "image/jpeg",
        "WEBP": "image/webp",
        "PNG": "image/png",
    }

    ext = ext_map.get(fmt, "jpg")
    mimetype = mime_map.get(fmt, "image/jpeg")
    return fmt, ext, mimetype


def compress_image(
    file_stream,
    max_width=1280,
    max_height=1280,
    quality=70,
    keep_resolution=False,
    output_format="jpeg",
):
    """
    Compress image by:
    1. Optionally resizing to fit within (max_width x max_height) while keeping aspect ratio.
    2. Reducing quality.

    Returns (BytesIO, format_str, ext, mimetype).
    """
    image = Image.open(file_stream)
    original_format = image.format

    width, height = image.size

    # Make sure sizes are valid
    max_width = max(50, int(max_width))
    max_height = max(50, int(max_height))

    # Resize only if not keeping original resolution
    if not keep_resolution:
        ratio = min(max_width / width, max_height / height, 1)  # never upscale
        if ratio < 1:
            new_size = (int(width * ratio), int(height * ratio))
            image = image.resize(new_size, Image.LANCZOS)

    fmt, ext, mimetype = _resolve_format(output_format, original_format)

    # Convert mode depending on output format
    if fmt in ("JPEG", "WEBP") and image.mode in ("RGBA", "P"):
        image = image.convert("RGB")

    buffer = io.BytesIO()
    image.save(buffer, format=fmt, optimize=True, quality=quality)
    buffer.seek(0)
    return buffer, fmt, ext, mimetype


def enhance_image(
    file_stream,
    max_width=None,
    max_height=None,
    quality=90,
    keep_resolution=False,
    output_format="jpeg",
):
    """
    Light enhancement:
    - Optional mild upscale (not more than 1.5x) if NOT keeping resolution.
    - Sharpen filter.
    - Save at higher quality.
    """
    image = Image.open(file_stream)
    original_format = image.format
    width, height = image.size

    if not keep_resolution and max_width and max_height:
        try:
            max_width = max(50, int(max_width))
            max_height = max(50, int(max_height))
        except ValueError:
            max_width = max_height = None

        if max_width and max_height:
            ratio = min(max_width / width, max_height / height)
            # allow only mild upscale, not more than 1.5x
            ratio = min(max(ratio, 1), 1.5)
            if ratio != 1:
                new_size = (int(width * ratio), int(height * ratio))
                image = image.resize(new_size, Image.LANCZOS)

    # Convert if needed
    fmt, ext, mimetype = _resolve_format(output_format, original_format)
    if fmt in ("JPEG", "WEBP") and image.mode in ("RGBA", "P"):
        image = image.convert("RGB")

    # Sharpen
    image = image.filter(ImageFilter.SHARPEN)

    buffer = io.BytesIO()
    image.save(buffer, format=fmt, optimize=True, quality=quality)
    buffer.seek(0)
    return buffer, fmt, ext, mimetype


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "image" not in request.files:
            flash("No file part in the form.")
            return redirect(request.url)

        file = request.files["image"]

        if file.filename == "":
            flash("No file selected.")
            return redirect(request.url)

        mode = request.form.get("mode", "compress")
        output_format = request.form.get("output_format", "jpeg")
        keep_resolution = request.form.get("keep_resolution") == "on"

        # Quality
        try:
            quality = int(request.form.get("quality", 70))
        except ValueError:
            quality = 70
        quality = max(10, min(quality, 95))

        # Size
        try:
            max_width = int(request.form.get("max_width", 1280))
            max_height = int(request.form.get("max_height", 1280))
        except ValueError:
            flash("Width and height must be numbers.")
            return redirect(request.url)

        # File name base
        original_name = secure_filename(file.filename)
        if not original_name:
            original_name = "image"
        name_without_ext = os.path.splitext(original_name)[0]

        try:
            if mode == "enhance":
                quality_for_save = max(quality, 85)  # enhance prefers higher quality
                optimized_file, fmt, ext, mimetype = enhance_image(
                    file_stream=file.stream,
                    max_width=max_width,
                    max_height=max_height,
                    quality=quality_for_save,
                    keep_resolution=keep_resolution,
                    output_format=output_format,
                )
                suffix = "_enhanced"
            else:
                optimized_file, fmt, ext, mimetype = compress_image(
                    file_stream=file.stream,
                    max_width=max_width,
                    max_height=max_height,
                    quality=quality,
                    keep_resolution=keep_resolution,
                    output_format=output_format,
                )
                suffix = "_compressed"
        except Exception as e:
            print("Error while optimizing image:", e)
            flash("Error while processing the image. Try another file.")
            return redirect(request.url)

        download_name = f"{name_without_ext}{suffix}.{ext}"

        return send_file(
            optimized_file,
            as_attachment=True,
            download_name=download_name,
            mimetype=mimetype,
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
