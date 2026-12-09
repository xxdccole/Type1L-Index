#!/bin/bash
# pass-2026-12-09 (copied from pass-2026-12-02/stage_validate.sh): validate working files on a fresh clone of main (read-only; nothing pushed) and build the Dec 9 bundle.
set -e
W=/workspace/type1l-index; V=/tmp/t1l-v09; P=/workspace/publish-1209
EXC="--exclude=ev --exclude=__pycache__ --exclude=page/canvas-* --exclude=page/*/canvas-* --exclude=*.log --exclude=cache09.jsonl --exclude=cache09c.jsonl --exclude=hits09new.json --exclude=verify09-*.json --exclude=screen09.txt --exclude=prior-queries-dec03.json --exclude=_helpers.txt --exclude=apply09_head.py --exclude=apply09_body.py --exclude=apply09_tail.py --exclude=*.pyc --exclude=*.tmp"
rm -rf $V; git clone -q https://github.com/xxdccole/Type1L-Index $V
cd $V && git log --oneline | head -1
cp $W/site-data.json $V/data/site-data.json
cp $W/research/resource-notes.json $V/data/resource-notes.json
cp $W/index.md $V/research/index.md
cp $W/research-ledger.json $V/research/research-ledger.json
cp $W/research/portable/candidates.jsonl $W/research/portable/verified-sources.jsonl $V/research/
cp $W/research/review-retry.jsonl $W/research/review-retry.md $V/research/
cp $W/research/DAILY-2026-12-09-HANDOFF.md $V/research/
D=pass-2026-12-09
rm -rf $V/research/$D; mkdir -p $V/research/$D
(cd $W/research/$D && tar cf - $EXC .) | (cd $V/research/$D && tar xf -)
# provenance of the folded-in, unpublished Dec 3 run (small files only; its raw harvest is not shipped)
mkdir -p $V/research/$D/dec03 && cp $W/research/pass-2026-12-03/{disc03.py,screen-excl.json,retry_h.py,verify03.py} $V/research/$D/dec03/
mkdir -p $V/research/$D/ev-pages && cp $W/research/$D/ev/*-baztech.html $W/research/$D/ev/*-sudoc-*.html $W/research/$D/ev/airiti-ijprt-2015-8-5-315.html $V/research/$D/ev-pages/
cd $V && python3 scripts/build.py --validate && python3 scripts/build.py && python3 scripts/check_site.py
grep -o '[0-9]* leads' $V/review/index.html | head -2 || true
rm -rf $P; mkdir -p $P/stage/data $P/stage/research
cp $V/data/site-data.json $V/data/resource-notes.json $P/stage/data/
for f in index.md research-ledger.json candidates.jsonl verified-sources.jsonl review-retry.md review-retry.jsonl DAILY-2026-12-09-HANDOFF.md; do cp $V/research/$f $P/stage/research/; done
cp -r $V/research/$D $P/stage/research/
cd $P && tar czf publish-2026-12-09.tar.gz stage && sha256sum publish-2026-12-09.tar.gz | tee publish-2026-12-09.tar.gz.sha256 && du -sh publish-2026-12-09.tar.gz
