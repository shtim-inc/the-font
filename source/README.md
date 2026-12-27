# How the font is built

```
python3 -m pip install -r source/requirements.txt    # Python 3.12 or newer
bash source/build.sh                                 # about 3 minutes; the fonts come out in source/out
python3 source/compare.py                            # the same as the files in fonts/?
bash source/checks.sh                                # does anything touch, does every vowel stand in its place?
```

- `letters.txt`: the Hebrew letters, each drawn from a few points; `pen.py` and `letters.py` read it, `heavy.py` makes the Bold.
- `marks.py`: the nekudot, taamim and Hebrew signs. `build.py`: the taggim, and each letter put together with its marks.
- `rooms.py`, `solve.py`, `spacing.py`: the white between letters, also where their marks would meet. [Where each vowel stands](PLACES.md).
- `latin.py`: the Latin letters, digits and remaining signs, from Frank Ruhl Libre (`frank-ruhl-libre`).
- `make.py`: writes the font files.
- `data`: which letters and marks stand side by side in 872,525 different words. `data.py` reads it; `texts.py` counts it anew and is hardly ever needed.
- `check.py`, `center.py`: the checks. What `check.py` still lists are slips in the texts, such as six kamatzim under one letter.
- `specimen.py`: the picture on the front page. `look.py`: a sheet of all the marks.
- `font_profile.py`: the install file for iPhone and iPad.
