#!/bin/bash
# pass-2026-12-01: validate working files on a fresh clone of main (read-only; nothing pushed) and build the combined Nov 30 + Dec 1 bundle.
set -e
W=/workspace/type1l-index; V=/tmp/t1l-v01; P=/workspace/publish-1201
EXC="--exclude=api-hits*.json --exclude=new-hits*.json --exclude=selected*.json --exclude=landing --exclude=ev --exclude=dedupe-dup*.json --exclude=__pycache__ --exclude=plan.json --exclude=page/canvas-* --exclude=all-hits.json --exclude=*.log --exclude=cache-urls.jsonl --exclude=cache01.jsonl --exclude=hits01.json --exclude=verify01*.json --exclude=*.pyc --exclude=*.tmp"
rm -rf $V; git clone -q https://github.com/xxdccole/Type1L-Index $V
cd $V && git log --oneline | head -1
cp $W/site-data.json $V/data/site-data.json
cp $W/research/resource-notes.json $V/data/resource-notes.json
cp $W/index.md $V/research/index.md
cp $W/research-ledger.json $V/research/research-ledger.json
cp $W/research/portable/candidates.jsonl $W/research/portable/verified-sources.jsonl $V/research/
cp $W/research/review-retry.jsonl $W/research/review-retry.md $V/research/
cp $W/research/DAILY-2026-11-30-HANDOFF.md $W/research/DAILY-2026-12-01-HANDOFF.md $V/research/
for D in pass-2026-11-30 pass-2026-12-01; do
  rm -rf $V/research/$D; mkdir -p $V/research/$D
  (cd $W/research/$D && tar cf - $EXC .) | (cd $V/research/$D && tar xf -)
done
mkdir -p $V/research/pass-2026-11-30/ev-rosap && cp $W/research/pass-2026-11-30/ev/rosap/*.txt $V/research/pass-2026-11-30/ev-rosap/
mkdir -p $V/research/pass-2026-12-01/ev-pages && cp $W/research/pass-2026-12-01/ev/{jalc-176.json,dergipark-367873.html,umm-2211.html} $V/research/pass-2026-12-01/ev-pages/
cd $V && python3 scripts/build.py --validate && python3 scripts/build.py && python3 scripts/check_site.py
rm -rf $P; mkdir -p $P/stage/data $P/stage/research
cp $V/data/site-data.json $V/data/resource-notes.json $P/stage/data/
for f in index.md research-ledger.json candidates.jsonl verified-sources.jsonl review-retry.md review-retry.jsonl DAILY-2026-11-30-HANDOFF.md DAILY-2026-12-01-HANDOFF.md; do cp $V/research/$f $P/stage/research/; done
cp -r $V/research/pass-2026-11-30 $V/research/pass-2026-12-01 $P/stage/research/
cd $P && tar czf publish-2026-12-01.tar.gz stage && sha256sum publish-2026-12-01.tar.gz | tee publish-2026-12-01.tar.gz.sha256 && du -sh publish-2026-12-01.tar.gz
