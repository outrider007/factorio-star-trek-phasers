#!/usr/bin/env python3
"""Creates thumbnail.png (144x144, mod portal size) from the generated icons."""
import os
from PIL import Image, ImageDraw, ImageFilter
root = os.path.join(os.path.dirname(__file__), "..")
img = Image.new("RGBA", (144, 144), (22, 26, 36, 255))
beam = Image.new("RGBA", (144, 144), (0, 0, 0, 0))
ImageDraw.Draw(beam).rectangle([78, 66, 144, 76], fill=(255, 130, 50, 230))
img.alpha_composite(beam.filter(ImageFilter.GaussianBlur(5)))
img.alpha_composite(Image.open(os.path.join(root, "graphics/icons/type2.png")).resize((128, 128), Image.LANCZOS), (4, 6))
img.save(os.path.join(root, "thumbnail.png"))
