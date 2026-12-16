#!/bin/bash
# pass-2026-12-16 (copied from pass-2026-12-12/stage_validate.sh): validate working files on a fresh clone of main (read-only; nothing pushed) and build the Dec 16 bundle.
set -e
W=/workspace/type1l-index; V=/tmp/t1l-v16; P=/workspace/publish-1216
EXC="--exclude=./ev --exclude=./ev2 --exclude=__pycache__ --exclude=page/canvas-* --exclude=page/*/canvas-* --exclude=*.log --exclude=cache12c.jsonl --exclude=cache16c.jsonl --exclude=hits12new.json --exclude=hits16new.json --exclude=verify12-*.json --exclude=verify16-*.json --exclude=screen12.txt --exclude=screen16.txt --exclude=publish-2026-12-16.tar.gz* --exclude=*.pyc --exclude=*.tmp --exclude=publish-2026-12-16.tar.gz*"
rm -rf $V; git clone -q https://github.com/xxdccole/Type1L-Index $V
cd $V && git log --oneline | head -1
cp $W/site-data.json $V/data/site-data.json
cp $W/research/resource-notes.json $V/data/resource-notes.json
cp $W/index.md $V/research/index.md
cp $W/research-ledger.json $V/research/research-ledger.json
cp $W/research/portable/candidates.jsonl $W/research/portable/verified-sources.jsonl $V/research/
cp $W/research/review-retry.jsonl $W/research/review-retry.md $V/research/
cp $W/research/DAILY-2026-12-16-HANDOFF.md $V/research/
D=pass-2026-12-16
rm -rf $V/research/$D; mkdir -p $V/research/$D
(cd $W/research/$D && tar cf - $EXC .) | (cd $V/research/$D && tar xf -)
# small evidence pages for the retry-list promotions (raw PDF files are not shipped; their first-page text is)
mkdir -p $V/research/$D/ev-pages && cp $W/research/$D/ev-pages/* $V/research/$D/ev-pages/
cd $V && python3 scripts/build.py --validate && python3 scripts/build.py && python3 scripts/check_site.py
grep -o '[0-9]* leads' $V/review/index.html | head -2 || true
rm -rf $P; mkdir -p $P/stage/data $P/stage/research
cp $V/data/site-data.json $V/data/resource-notes.json $P/stage/data/
for f in index.md research-ledger.json candidates.jsonl verified-sources.jsonl review-retry.md review-retry.jsonl DAILY-2026-12-16-HANDOFF.md; do cp $V/research/$f $P/stage/research/; done
cp -r $V/research/$D $P/stage/research/
cd $P && tar czf publish-2026-12-16.tar.gz stage && sha256sum publish-2026-12-16.tar.gz | tee publish-2026-12-16.tar.gz.sha256 && du -sh publish-2026-12-16.tar.gz
