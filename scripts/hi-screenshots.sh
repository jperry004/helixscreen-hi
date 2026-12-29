#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
#
# Creality Hi build: capture every main screen at the Hi's 240x320, headless.
# Usage: scripts/hi-screenshots.sh [out_dir] [extra helix-screen flags...]
set -uo pipefail
OUT="${1:-hi-screenshots}"; shift || true
mkdir -p "$OUT"
export SDL_VIDEODRIVER=dummy
TOKENS=(home print-status print-live filament extrusion print-select nozzle-temp bed-temp
        controls motion fan settings advanced display ams)
fail=0
for t in "${TOKENS[@]}"; do
    rm -f "/tmp/ui-screenshot-hi-$t.png"
    if ./scripts/screenshot.sh helix-screen "hi-$t" "$t" --test -s 240x320 "$@" >"$OUT/$t.log" 2>&1 &&
        [ -f "/tmp/ui-screenshot-hi-$t.png" ]; then
        cp "/tmp/ui-screenshot-hi-$t.png" "$OUT/$t.png"
        echo "ok   $t"
    else
        echo "FAIL $t (see $t.log)"; fail=1
    fi
done
exit $fail
