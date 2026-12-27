# The Font by Shtim

A Hebrew text font with nekudot, taamim and taggim, Regular and Bold. Free for any use. Version 4.130.

![The letters of the font, with taggim, with nekudot and taamim, and in Bold](specimen.png)

**To use it:** download it from [font.shtim.us](https://font.shtim.us), or take the files from [`fonts/`](fonts).

**To suggest a change:** open an [issue](../../issues/new/choose). No code needed. More in [CONTRIBUTING.md](CONTRIBUTING.md).

## What is here
| Folder | What it holds |
|---|---|
| `fonts/ttf` | For computers, phones, Word and apps. The two "Taggim" files are the same font with the taggim always on. |
| `fonts/webfonts` | For websites (WOFF2). |
| `source` | Everything the font is built from. [How it is built](source/README.md). |

## On a website
```css
@font-face { font-family: 'The Font by Shtim'; font-weight: 400; font-display: swap; src: url('TheFontByShtim.woff2') format('woff2'); }
@font-face { font-family: 'The Font by Shtim'; font-weight: 700; font-display: swap; src: url('TheFontByShtim-Bold.woff2') format('woff2'); }
.hebrew { font-family: 'The Font by Shtim', 'Times New Roman', serif; line-height: 1.8; }
.hebrew.taggim { font-feature-settings: "ss06"; }
```
Shva na and dagesh chazak have their own shapes: write a shva (U+05B0) or a dagesh (U+05BC) followed by U+FE00.

## License
[SIL Open Font License 1.1](LICENSE.txt). Use it, share it, change it, put it in a book, a site or an app, also commercially. Keep the copyright notice and the
license with it, don't sell the font files by themselves, and keep a changed version under the same license. No warranty. Who made which part is in [NOTICE.md](NOTICE.md).

By Shtim, Inc. info@shtim.us
