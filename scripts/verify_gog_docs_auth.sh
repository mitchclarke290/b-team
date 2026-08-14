#!/usr/bin/env bash
# Quick smoke test after gog OAuth setup for B-Team Docs read access.
set -euo pipefail

ACCOUNT="${GOG_ACCOUNT:-mitchell@adaptingsocial.com}"
TEMPLATE_DOC="1IxPmVt1OoRmy2Q3s4Ma1qlwVMYoRrUWLJ10OD-glswQ"
SAMPLE_CLIENT_DOC="1aMeiGVkyfcqXmBkw1R-wiwYRGVY1HgqD0Wsnt4hgKkI"

echo "== gog auth status =="
gog auth status
echo
echo "== stored accounts =="
gog auth list
echo
echo "== template doc (first 20 lines) =="
gog docs cat "$TEMPLATE_DOC" -a "$ACCOUNT" | head -20
echo
echo "== simply solar campaign brief (first 20 lines) =="
gog docs cat "$SAMPLE_CLIENT_DOC" -a "$ACCOUNT" | head -20
echo
echo "OK — Docs read access works for $ACCOUNT"
