from pathlib import Path
from PIL import Image

SRC_DIR = Path(r"C:\Users\begti\Downloads\png to pbm")
OUT_DIR = SRC_DIR / "pbm_out"
OUT_DIR.mkdir(exist_ok=True)

TARGET_SIZE = (250, 122)

png_files = sorted(SRC_DIR.glob("*.png"))
if not png_files:
    print("No .png files found in:", SRC_DIR)
else:
    for png_path in png_files:
        img = Image.open(png_path)
        # Convert RGBA/palette images cleanly onto a white background if needed
        if img.mode in ("RGBA", "LA") or ("transparency" in img.info):
            bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
            img = Image.alpha_composite(bg.convert("RGBA"), img.convert("RGBA")).convert("RGB")
        else:
            img = img.convert("RGB")

        # Stretch to 250x122 and convert to 1-bit monochrome (PBM P4)
        img_1bit = img.resize(TARGET_SIZE, Image.Resampling.LANCZOS).convert("1")
        out_path = OUT_DIR / (png_path.stem + ".pbm")
        img_1bit.save(out_path)
        print("Saved:", out_path)