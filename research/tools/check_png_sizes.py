from pathlib import Path
from PIL import Image

p = Path(r"G:\The Last of Us - Part II Remastered\discord-rpc\pngs\No Return\characters")
for f in sorted(p.glob("*.png")):
    with Image.open(f) as im:
        print(f"{f.name}\t{im.size[0]}x{im.size[1]}\t{im.mode}")
