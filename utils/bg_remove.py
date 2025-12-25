from rembg import remove
from PIL import Image
import io

def remove_background(input_path, output_path):
    with open(input_path, "rb") as f:
        input_image = f.read()

    output_image = remove(input_image)
    img = Image.open(io.BytesIO(output_image))
    img.save(output_path, "PNG")
