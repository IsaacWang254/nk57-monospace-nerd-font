#!/usr/bin/env python3
"""
Normalise the name tables of the patched NK57 faces into one RIBBI family.

The Nerd Fonts patcher derives each output font's family from the *source*
file's name table. NK57 ships every face as its own family ("NK57 Monospace
Rg", "NK57 Monospace Bd", ...), so patching four faces yields four separate
single-face families and a terminal can no longer resolve bold or italic from
the regular.

Passing --name to the patcher does not fix this: a concrete name-string
replaces the subfamily too, so every face becomes "Regular" and they overwrite
each other on disk.

So: patch with the patcher's natural naming (distinct filenames), then rewrite
the names here. Style is read from the font itself (weight class + italic
angle) rather than parsed out of the filename.
"""
import sys, os
from fontTools.ttLib import TTFont

FAMILY = "NK57 Monospace Nerd Font Mono"
PS_FAMILY = FAMILY.replace(" ", "")

WINDOWS, MAC = (3, 1, 0x409), (1, 0, 0)


def style_of(font):
    weight = font["OS/2"].usWeightClass
    italic = font["post"].italicAngle != 0 or bool(font["head"].macStyle & 0b10)
    bold = weight >= 600
    if bold and italic:
        return "Bold Italic", 700, True, True
    if bold:
        return "Bold", 700, True, False
    if italic:
        return "Italic", 400, False, True
    return "Regular", 400, False, False


def set_name(font, nid, value):
    for plat, enc, lang in (WINDOWS, MAC):
        font["name"].setName(value, nid, plat, enc, lang)


def fix(path):
    font = TTFont(path)
    style, weight, bold, italic = style_of(font)

    full = FAMILY if style == "Regular" else f"{FAMILY} {style}"
    ps = f"{PS_FAMILY}-{style.replace(' ', '')}"

    set_name(font, 1, FAMILY)          # family
    set_name(font, 2, style)           # subfamily (RIBBI only)
    set_name(font, 3, f"{ps};{full}")  # unique id
    set_name(font, 4, full)            # full name
    set_name(font, 6, ps)              # postscript name

    # Typographic family/subfamily are redundant for a plain RIBBI set and
    # only give the OS a second, conflicting opinion. Drop them.
    for nid in (16, 17):
        font["name"].removeNames(nid)

    # Keep the binary style bits agreeing with the strings, or macOS and
    # fontconfig will disagree with each other about which face is bold.
    font["OS/2"].usWeightClass = weight
    fs = font["OS/2"].fsSelection & ~0b100001  # clear ITALIC(0) + BOLD(5)
    mac = font["head"].macStyle & ~0b11
    if italic:
        fs |= 1 << 0
        mac |= 1 << 1
    if bold:
        fs |= 1 << 5
        mac |= 1 << 0
    if not bold and not italic:
        fs |= 1 << 6                    # REGULAR
    else:
        fs &= ~(1 << 6)
    font["OS/2"].fsSelection = fs
    font["head"].macStyle = mac

    out = os.path.join(os.path.dirname(path), f"{ps}.otf")
    font.save(out)
    if os.path.abspath(out) != os.path.abspath(path):
        os.remove(path)
    print(f"  {os.path.basename(path)}\n    -> {full}  [{os.path.basename(out)}]")
    return out


if __name__ == "__main__":
    targets = sys.argv[1:]
    if not targets:
        print("usage: fix_names.py <patched.otf> [...]", file=sys.stderr)
        sys.exit(1)
    print("Rewriting name tables:")
    for t in targets:
        fix(t)
