# Suggesting a change

Every suggestion is read. You need a free GitHub account, or write to info@shtim.us.

## Without any code
Open an [issue](../../issues/new/choose) and pick one:
- **Something looks wrong:** a mark in the wrong place, letters that touch, a word that comes out badly.
- **I have a suggestion:** a letter, a mark, a sign that is missing, the spacing.

A picture helps most, with the word itself typed out so that we can try it.

Issues are public. Leave out anything private, also in pictures.

## With code
1. Change what you like in `source`. The letters are in `letters.txt`, the marks in `marks.py`. [How it is built](source/README.md).
2. Build it: `bash source/build.sh`, then `bash source/checks.sh`.
3. Open a pull request with a picture of before and after. Leave the files in `fonts` as they are: they change only with a new version.

GitHub builds your change by itself and keeps the finished fonts beside the pull request for a while, to try them.

A few things are the way they are on purpose:
- Nothing touches: not letters, not nekudot, not taamim, not taggim.
- A vowel stands on the foot of ד ר ו ז, and in line with the dagesh in ת and many others. [The whole list](source/PLACES.md).
- Shva na and dagesh chazak look different from shva nach and dagesh kal, but not loud.

## The license of what you send
By sending a change you agree that it goes out under this font's license, the SIL Open Font License 1.1, and that it is yours to give. Don't send drawings taken from another font.
