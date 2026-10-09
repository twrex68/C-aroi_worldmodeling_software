from PIL import Image

im = Image.open(r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\images\2.webp").convert("RGB")
OUT = r"C:\Users\Zakalwe\AppData\Local\Temp\claude\C--Users-Zakalwe-Documents-Claude-Projects-C-aroi-Worldbuilding\ce718594-4537-439e-87f5-aa6cb1b58c0f\scratchpad\builder_RET\code\break_crops"

crops = {
    "comp12_top": (540, 30, 650, 110),
    "comp15_after": (1070, 320, 1200, 440),
    "comp15_before_mirror": (70, 320, 200, 440),  # same y, mirrored to before-panel x (assuming ~1000px offset)
}
for name, (x0, y0, x1, y1) in crops.items():
    crop = im.crop((x0, y0, x1, y1)).resize(((x1 - x0) * 6, (y1 - y0) * 6), Image.NEAREST)
    crop.save(f"{OUT}/r138_{name}.png")
    print("saved", name)
