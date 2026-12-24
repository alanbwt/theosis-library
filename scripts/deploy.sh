#!/bin/zsh
# Deploy the site as two Cloudflare Pages projects, so neither meets the 20,000-file limit:
#   theosis-scans    every photograph under /assets/scans/ (always its production branch; files are only added)
#   theosis-library  everything else, with photograph addresses pointing at the scans project
#
# Usage:  zsh scripts/deploy.sh <branch>        branch "main" is production; any other name is a preview
#         zsh scripts/deploy.sh --stage-only    build .deploy/ and stop (to inspect or count)
#
# The working tree is not changed: .deploy/ holds copy-on-write clones (APFS), rewritten there.
# The Cloudflare credentials come from the environment (see the project memory for the file that sets them).
set -e
cd "$(dirname "$0")/.."
BRANCH="${1:?usage: deploy.sh <branch>|--stage-only}"
SCANS_HOST="${SCANS_HOST:-https://theosis-scans.pages.dev}"
ACCOUNT="${CLOUDFLARE_ACCOUNT_ID:?set CLOUDFLARE_ACCOUNT_ID}"

rm -rf .deploy
mkdir -p .deploy/scans/assets
cp -cR site .deploy/main
rm -rf .deploy/main/assets/scans
cp -cR site/assets/scans .deploy/scans/assets/scans

python3 - "$SCANS_HOST" <<'PY'
import re, sys
from pathlib import Path
host = sys.argv[1].rstrip("/")
pat = re.compile(r"(?:https://theosislibrary\.com)?/assets/scans/")
n = files = 0
for f in Path(".deploy/main").rglob("*"):
    if f.suffix not in (".html", ".js", ".json", ".xml", ".css", ".txt") or not f.is_file():
        continue
    s = f.read_text(encoding="utf-8")
    t, k = pat.subn(host + "/assets/scans/", s)
    if k:
        f.write_text(t, encoding="utf-8"); n += k; files += 1
print(f"deploy: {n} photograph addresses rewritten in {files} files")
r = Path(".deploy/main/_redirects")
r.write_text(r.read_text(encoding="utf-8").rstrip("\n") + f"\n# photographs live in their own project\n/assets/scans/* {host}/assets/scans/:splat 302\n", encoding="utf-8")
Path(".deploy/scans/_headers").write_text("/assets/scans/*\n  Cache-Control: public, max-age=31536000, immutable\n  Access-Control-Allow-Origin: *\n  X-Robots-Tag: noindex\n", encoding="utf-8")
Path(".deploy/scans/index.html").write_text('<!DOCTYPE html><meta charset="utf-8"><title>Theosis Library photographs</title><meta http-equiv="refresh" content="0; url=https://theosislibrary.com/"><p>Photographs for <a href="https://theosislibrary.com/">Theosis Library</a>.</p>\n', encoding="utf-8")
PY

echo "deploy: main $(find .deploy/main -type f | wc -l | tr -d ' ') files, scans $(find .deploy/scans -type f | wc -l | tr -d ' ') files (limit 20000 each)"
[ "$BRANCH" = "--stage-only" ] && exit 0

npx wrangler pages deploy .deploy/scans --project-name theosis-scans --branch main --commit-dirty=true
npx wrangler pages deploy .deploy/main --project-name theosis-library --branch "$BRANCH" --commit-dirty=true
