#!/bin/bash
# After build.sh: does anything touch, and does every vowel stand in its place? Needs a few minutes.
set -e; cd "$(dirname "$0")"
for x in "" -Bold; do python3 check.py out/TheFontByShtim$x.ttf; python3 check.py out/TheFontByShtim$x.ttf taggim; python3 center.py out/TheFontByShtim$x.ttf; done
