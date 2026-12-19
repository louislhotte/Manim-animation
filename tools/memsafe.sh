#!/bin/bash
# tools/memsafe.sh: run one command only if this Mac has room for it, and stop it if the
# room runs out. For renders and local-model jobs on a machine that is busy with other
# sessions (written for animations/Mistral5, 19 Dec 2026).
#
#   tools/memsafe.sh [-w] [-s START_PCT] [-f FLOOR_PCT] [-r MAX_RSS_MB] [-i SECONDS] [-l LOG] -- command args...
#
#   tools/memsafe.sh -w -s 25 -f 18 -r 1800 -- ./render.sh scene --quick --check    # a 480p check
#   tools/memsafe.sh    -s 30 -f 22 -r 3000 -- ./render.sh scene -q h               # a 1080p60 scene
#
# Before starting: the system-wide free memory (what `memory_pressure` reports: free +
# reclaimable) must be at least START_PCT, and the kernel's pressure level must be
# "normal" (1), or at most "warning" (2) with -w (a light job). Otherwise nothing is
# started (exit 3).
# While it runs (every SECONDS, default 2): the command and all its children are killed
# (exit 4) if
#   * free memory falls under FLOOR_PCT, or
#   * the kernel reports "critical" (4), or, without -w, "warning" (2) twice in a row, or
#   * the command's own process group grows past MAX_RSS_MB (GPU memory held by mlx
#     is not in that figure: cap mlx's cache in the script itself).
# The peak of the command and the lowest free memory seen are printed at the end.
# Render scenes one at a time: this watches one command, not the sum of several.
START=22; FLOOR=12; MAXRSS=7000; LOG=/dev/null; LIGHT=0; EVERY=2
while [ $# -gt 0 ]; do
  case "$1" in
    -s) START="$2"; shift 2 ;;
    -f) FLOOR="$2"; shift 2 ;;
    -r) MAXRSS="$2"; shift 2 ;;
    -l) LOG="$2"; shift 2 ;;
    -i) EVERY="$2"; shift 2 ;;   # seconds between two checks
    -w) LIGHT=1; shift ;;   # a light job (a 480p check): may start and run at "warning", never at "critical"
    --) shift; break ;;
    *) echo "memsafe: unknown option $1" >&2; exit 2 ;;
  esac
done

free_pct() { memory_pressure 2>/dev/null | awk -F': ' '/free percentage/ {gsub("%","",$2); print $2+0}'; }
level()    { sysctl -n kern.memorystatus_vm_pressure_level 2>/dev/null || echo 1; }
swap_used() { sysctl -n vm.swapusage | awk '{gsub("M","",$6); printf "%.1f", $6/1024}'; }
tree_rss() {  # MB used by the process group $1
  ps -axo pgid=,rss= | awk -v g="$1" '$1==g {s+=$2} END {printf "%d", s/1024}'
}

F=$(free_pct); L=$(level)
echo "memsafe: before start: ${F}% free, pressure level ${L} (1 = normal), swap used $(swap_used) GB"
OKLEVEL=1; [ "$LIGHT" = "1" ] && OKLEVEL=2
if [ "${F:-0}" -lt "$START" ] || [ "$L" -gt "$OKLEVEL" ]; then
  echo "memsafe: NOT STARTED: needs at least ${START}% free and a pressure level of at most ${OKLEVEL}" >&2
  exit 3
fi

set -m                       # the command gets its own process group
nice -n 10 "$@" > "$LOG" 2>&1 &
PID=$!
PEAK=0; LOW=$F; WARN=0; WHY=""
while kill -0 "$PID" 2>/dev/null; do
  sleep "$EVERY"
  F=$(free_pct); L=$(level); R=$(tree_rss "$PID")
  [ "${R:-0}" -gt "$PEAK" ] && PEAK=$R
  [ -n "$F" ] && [ "$F" -lt "$LOW" ] && LOW=$F
  if [ "$L" = "2" ]; then WARN=$((WARN + 1)); else WARN=0; fi
  if [ -n "$F" ] && [ "$F" -lt "$FLOOR" ]; then WHY="free memory fell to ${F}% (floor ${FLOOR}%)"; fi
  if [ "$L" = "4" ]; then WHY="kernel memory pressure is critical"; fi
  if [ "$WARN" -ge 2 ] && [ "$LIGHT" != "1" ]; then WHY="kernel memory pressure is at warning"; fi
  if [ "${R:-0}" -gt "$MAXRSS" ]; then WHY="the command grew to ${R} MB (limit ${MAXRSS} MB)"; fi
  if [ -n "$WHY" ]; then
    kill -TERM -- "-$PID" 2>/dev/null; sleep 2; kill -KILL -- "-$PID" 2>/dev/null
    echo "memsafe: STOPPED: $WHY. Peak ${PEAK} MB, lowest free ${LOW}%." >&2
    exit 4
  fi
done
wait "$PID"; RC=$?
echo "memsafe: done (exit $RC). Peak of the command ${PEAK} MB, lowest free ${LOW}%, now $(free_pct)% free, swap used $(swap_used) GB."
exit $RC
