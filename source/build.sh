#!/bin/bash
# Builds every font file from the drawings into out/. Needs Python 3.12 or newer and the packages in requirements.txt. No internet, a few minutes.
set -e; cd "$(dirname "$0")"; mkdir -p run out
one() { x=$([ $1 = Bold ] && echo -Bold || true); python3 solve.py $1; python3 make.py $1 out/TheFontByShtim$x.ttf; python3 make.py $1 out/TheFontByShtimTaggim$x.ttf --taggim; }
python3 cache.py Regular; python3 cache.py Bold; python3 rooms.py
one Regular; one Bold
