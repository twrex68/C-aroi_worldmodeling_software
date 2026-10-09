"""Agent K: read-only look at the older 'Southern front continents with island chain' art (2026-09-07)
and the new world art grid version around the islands, to see whether the clipped coasts exist in full anywhere."""
from pathlib import Path
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
OUT = Path(__file__).resolve().parent / "art"
LIB = Path(r"C:\Users\Zakalwe\Pictures\Cëaroi\Claude output")
for name in ["Southern front continents with island chain clean no grid.png",
             "Cëaroi front half Geo map clean no grid.png"]:
    im = Image.open(LIB / name).convert("RGB")
    sm = im.resize((im.size[0] // 8, im.size[1] // 8), Image.BILINEAR)
    tag = "southern_front" if name.startswith("Southern") else "front_half"
    sm.save(OUT / f"old_{tag}_div8.png")
    print(name, im.size, "->", sm.size)
