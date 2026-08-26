# NK57 Monospace Nerd Font

[NK57 Monospace](https://typodermicfonts.com/nk57-monospace/) by Ray Larabie,
patched with [Nerd Fonts](https://github.com/ryanoasis/nerd-fonts) glyphs for
terminal use.

Upstream Nerd Fonts does not ship an NK57 build, so this is patched locally.

| | |
|---|---|
| Family name | `NK57 Monospace Nerd Font Mono` |
| Faces | Regular, Bold, Italic, Bold Italic |
| Variant | Mono (single-width icons — every glyph occupies exactly one cell) |
| Glyph sets | `--complete` (all of them) |
| Patcher | Nerd Fonts FontPatcher v3.5.1 |

## Install

```sh
git clone https://github.com/IsaacWang254/nk57-monospace-nerd-font
cp nk57-monospace-nerd-font/fonts/*.otf ~/Library/Fonts/
```

Then set it in your terminal — for [Ghostty](https://ghostty.org):

```
font-family = "NK57 Monospace Nerd Font Mono"
```

The patched family is named distinctly from the original, so both can be
installed side by side without one shadowing the other.

## Why only four faces

NK57 ships 60 static faces — five widths (Condensed → Expanded) times six
weights, plus italics. All 60 share the typographic family `NK57 Monospace`,
but a terminal only ever resolves the RIBBI set: regular, bold, italic, bold
italic. Those come from the four normal-width faces, so those are what gets
patched. Patching all 60 would take roughly an hour and produce 56 files no
terminal would select.

## Rebuilding

```sh
brew install fontforge
curl -fLO https://github.com/ryanoasis/nerd-fonts/releases/latest/download/FontPatcher.zip
unzip FontPatcher.zip -d FontPatcher

./scripts/patch.sh ./FontPatcher          # patch the four faces
./scripts/fix_names.py fonts/*.otf        # normalise them into one family
```

`fix_names.py` needs `fonttools` (`pip install fonttools`).

### The naming problem, and why there are two steps

The patcher takes each output font's family from the *source* file's name
table. NK57 stores every face as its own family — `NK57 Monospace Rg`, `NK57
Monospace Bd`, and so on — so patching the four faces straight through yields
four separate single-face families. A terminal set to the regular face then
has no bold or italic to find.

The patcher's `--name` flag looks like the fix but isn't: a concrete
name-string replaces the *subfamily* as well, so all four faces come out
labelled `Regular`, land on the same output filename, and overwrite each other.

So the fonts are patched with the patcher's natural naming (which at least
keeps the filenames distinct) and the name tables are rewritten afterward.
`fix_names.py` reads each face's real style from its weight class and italic
angle, then sets the family, subfamily, full name, PostScript name, and the
`fsSelection` / `macStyle` bits so the strings and the binary style flags
agree.

## Licensing

The letterforms are public domain; the icons are not. See [LICENSE](LICENSE) —
NK57 itself is CC0, but several of the merged icon sets carry attribution
terms (Font Awesome and Codicons are CC BY 4.0).
