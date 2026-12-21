#!/usr/bin/env bash
# Stop hook: once per session, after the session passes N human prompts, remind the user to run /refine learn.
# Reads the hook JSON on stdin (session_id, transcript_path). Emits {"systemMessage": ...} or nothing. Never fails the turn.
export HOOK_JSON="$(cat)"
export THRESHOLD="${REFINE_LEARN_THRESHOLD:-30}"
python3 -I -c '
import json, sys, os
try:
    hook = json.loads(os.environ.get("HOOK_JSON") or "{}")
except Exception:
    sys.exit(0)
sid = hook.get("session_id") or ""
path = hook.get("transcript_path") or ""
if not sid or not path or not os.path.exists(path):
    sys.exit(0)
marker_dir = os.path.expanduser("~/.claude/reports/.learn-reminded")
os.makedirs(marker_dir, exist_ok=True)
marker = os.path.join(marker_dir, sid)
if os.path.exists(marker):
    sys.exit(0)
n = 0
with open(path, errors="replace") as f:
    for line in f:
        if "\"type\":\"user\"" not in line and "\"type\": \"user\"" not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        if o.get("type") != "user" or o.get("isSidechain"):
            continue
        if (o.get("origin") or {}).get("kind") not in (None, "human"):
            continue
        c = (o.get("message") or {}).get("content")
        if isinstance(c, list) and any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
            continue
        n += 1
threshold = int(os.environ.get("THRESHOLD", "30"))
if n >= threshold:
    open(marker, "w").close()
    print(json.dumps({"systemMessage": f"This session has {n} prompts. Run /refine learn before the transcript ages out, so the patterns feed CLAUDE.md and the skills."}))
' 2>/dev/null || true
