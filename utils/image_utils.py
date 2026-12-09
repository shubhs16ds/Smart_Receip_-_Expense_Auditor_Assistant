from PIL import Image
from io import BytesIO
def prepare_image(file):
    img = Image.open(file).convert("RGB")
    out = BytesIO()
    img.save(out, format="JPEG", quality=90)
    return out.getvalue()
