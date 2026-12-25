#!/bin/zsh
# Upload the photographs project (theosis-scans) in steps.
#
# wrangler registers uploaded files only when a whole deploy finishes, so one 4.6 GB deploy that drops
# near the end keeps nothing. This deploys a growing copy of .deploy/scans, a few hundred MB more each
# time; every finished step is kept, and a failed step is retried on its own. The last step is the full
# set, so the project ends in the same state as `scripts/deploy.sh` would leave it.
#
# Usage:  scripts/deploy.sh --stage-only <branch>   (stages .deploy/scans)
#         scripts/upload_scans_in_steps.sh [MB per step, default 300]
set -u
cd "$(dirname "$0")/.."
SRC=.deploy/scans
STEP_DIR=.deploy/scans_step
MB=${1:-300}
[[ -d $SRC ]] || { echo "no $SRC: run scripts/deploy.sh --stage-only first"; exit 1; }
: "${CLOUDFLARE_ACCOUNT_ID:?set CLOUDFLARE_ACCOUNT_ID}"
: "${CLOUDFLARE_API_TOKEN:?load the deploy token first}"
rm -rf $STEP_DIR; mkdir -p $STEP_DIR
# the small fixed files go in every step
for f in _headers index.html; do [[ -f $SRC/$f ]] && cp $SRC/$f $STEP_DIR/; done
python3 - "$SRC" "$MB" > .deploy/scans_steps.txt <<'PY'
import os, sys
src, mb = sys.argv[1], int(sys.argv[2]) * 1024 * 1024
files = []
for root, _, names in os.walk(os.path.join(src, "assets")):
    for n in names:
        p = os.path.join(root, n)
        files.append((os.path.relpath(p, src), os.path.getsize(p)))
files.sort()
step, size = 1, 0
for rel, sz in files:
    if size + sz > mb and size > 0:
        step += 1; size = 0
    size += sz
    print(f"{step}\t{rel}")
PY
LAST=$(tail -1 .deploy/scans_steps.txt | cut -f1)
echo "$(wc -l < .deploy/scans_steps.txt | tr -d ' ') photographs in $LAST steps of about ${MB} MB"
for s in $(seq 1 $LAST); do
  awk -F'\t' -v s=$s '$1==s{print $2}' .deploy/scans_steps.txt | while IFS= read -r rel; do
    mkdir -p "$STEP_DIR/$(dirname "$rel")"
    cp -c "$SRC/$rel" "$STEP_DIR/$rel" 2>/dev/null || cp "$SRC/$rel" "$STEP_DIR/$rel"
  done
  ok=0
  for try in 1 2 3 4 5 6; do
    out=$(npx wrangler pages deploy $STEP_DIR --project-name theosis-scans --branch main --commit-dirty=true 2>&1 | grep -v "^Uploading" | tail -5)
    if echo "$out" | grep -q "Deployment complete"; then ok=1; break; fi
    echo "step $s try $try failed: $(echo "$out" | grep -m1 -i "error" | cut -c1-120)"
    sleep 30
  done
  [[ $ok == 1 ]] || { echo "STOPPED at step $s of $LAST"; exit 1; }
  echo "step $s of $LAST done ($(find $STEP_DIR -type f | wc -l | tr -d ' ') files live) $(date +%H:%M)"
done
echo "ALL DONE: $(find $STEP_DIR -type f | wc -l | tr -d ' ') files on theosis-scans"
