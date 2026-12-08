import sys
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

IDS = [32, 33, 34, 35, 37, 39, 40, 41, 42, 43, 44, 45, 46, 47] + list(range(48, 94)) + [95] + list(range(97, 126)) + [160, 166, 171, 172, 173, 177, 183, 187, 215, 247]
SIZE = 32
ADVANCE = 36
SCALE_W = 512
SCALE_H = 256
COLUMNS = SCALE_W // SIZE


def build(ttf: str, png: str, xml: str) -> None:
    cmap = TTFont(ttf).getBestCmap()
    font = ImageFont.truetype(ttf, SIZE)
    atlas = Image.new("RGBA", (SCALE_W, SCALE_H), (0, 0, 0, 0))
    lines = []
    slot = 0
    for code in IDS:
        if code not in cmap:
            continue
        x = (slot % COLUMNS) * SIZE
        y = (slot // COLUMNS) * SIZE
        slot += 1
        cell = Image.new("L", (SIZE, SIZE), 0)
        draw = ImageDraw.Draw(cell)
        draw.fontmode = "1"
        draw.text((0, 0), chr(code), font=font, fill=255)
        white = Image.new("RGBA", (SIZE, SIZE), (255, 255, 255, 255))
        atlas.paste(white, (x, y), cell)
        lines.append(
            '    <char id="%d" x="%d" y="%d" width="%d" height="%d" xoffset="0" yoffset="0" xadvance="%d" page="0" chnl="15" />'
            % (code, x, y, SIZE, SIZE, ADVANCE)
        )
    atlas.save(png)
    head = [
        '<?xml version="1.0"?>',
        "<font>",
        '  <info face="Press Start 2P" size="%d" bold="0" italic="0" charset="" unicode="1" stretchH="100" smooth="0" aa="0" padding="0,0,0,0" spacing="1,1" outline="0"/>' % SIZE,
        '  <common lineHeight="%d" base="%d" scaleW="%d" scaleH="%d" pages="1" packed="0" alphaChnl="0" redChnl="4" greenChnl="4" blueChnl="4"/>' % (SIZE, SIZE, SCALE_W, SCALE_H),
        "  <pages>",
        '    <page id="0" file="press_start_2p.png" />',
        "  </pages>",
        '  <chars count="%d">' % len(lines),
    ]
    with open(xml, "w") as handle:
        handle.write("\n".join(head + lines + ["  </chars>", "</font>", ""]))


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2], sys.argv[3])
