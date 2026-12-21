#!/usr/bin/env python3
"""Extract human prompts and turn-level signals from Claude Code or Codex session transcripts.

Usage:
  python3 -I extract_prompts.py --out prompts.md [--source claude|codex|all] [--since 7d|2026-10-01]
                                [--project SUBSTR] [--state state.json]

Reads ~/.claude/projects/*/*.jsonl (Claude Code) and/or ~/.codex/sessions/**/rollout-*.jsonl (Codex). Keeps only prompts the human typed. Drops tool results,
system reminders, skill bodies, compaction summaries and pasted blocks (replaced by [PASTE n chars]).
Never modifies the transcripts. Output is a markdown file: a numbers block, then one line per prompt.
"""
import argparse, collections, datetime as dt, glob, json, os, re, sys
from pathlib import Path

CMD = re.compile(r"<command-name>/?([^<]+)</command-name>")
CMD_ARGS = re.compile(r"<command-args>(.*?)</command-args>", re.S)
RUN = re.compile(r"\s*(run it|run|go for it|go|do it|yes|okay|ok|proceed)(?:\s+(?:please|pls))?[.!]*\s*", re.I)
STOPPED = 'stopped by a safety classifier'
SKIP_PREFIX = ('<local-command', '<system-reminder', '<task-notification',
               '[SYSTEM', '<bash-input', '<bash-stdout', '<user-memory', 'Base directory for this skill',
               'This session is being continued', 'Your response above was stopped')
CORR = re.compile(r"^\s*(no\b|not\b|nope|wrong|actually|i meant|don'?t|stop|wait|instead|that'?s not|why did|undo|revert)", re.I)
PASTE = re.compile(r"<pasted_content[^>]*>.*?</pasted_content>", re.S)
SECRET = re.compile(r"(sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
PATH = re.compile(
    r"(?<![\w:/])(?:/(?:Users|home|net|data|tmp|work|workspace|mnt|opt|srv)/|~/|\.{1,2}/|[A-Za-z]:[\\/])\S+"
    r"|(?<![\w:/.-])(?:[\w.-]+/)+[\w.-]+\.[A-Za-z0-9]{1,10}\b"
)

def parse_since(s):
    if not s: return None
    m = re.fullmatch(r"(\d+)d", s)
    if m: return (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=int(m.group(1)))).isoformat()
    return s

def prompt_text(o):
    m = o.get('message') or {}
    ct = m.get('content')
    if isinstance(ct, str): txt = ct
    elif isinstance(ct, list):
        if any(isinstance(b, dict) and b.get('type') == 'tool_result' for b in ct): return None, 0
        t = [b.get('text', '') for b in ct if isinstance(b, dict) and b.get('type') == 'text']
        imgs = sum(1 for b in ct if isinstance(b, dict) and b.get('type') == 'image')
        txt = '\n'.join(t) if t else ('' if imgs else None)
        if txt is None: return None, 0
        return txt, imgs
    else: return None, 0
    return txt, 0

CODEX_SKIP = ('<environment_context', '<subagent_notification', '<skill>', '<turn_aborted', '<codex_internal',
              '<send_user_message', '<user_instructions', '# AGENTS.md instructions', '<image name=', '</image>')
CODEX_TOOLS = ('function_call', 'custom_tool_call', 'web_search_call', 'tool_search_call', 'local_shell_call')

def codex_records(f):
    """Turn a Codex rollout into Claude-shaped records so one analysis covers both agents.
    Returns (records, cwd) or (None, None) for a subagent thread."""
    recs, cwd = [], ''
    with open(f, errors='replace') as transcript:
        for line in transcript:
            try: o = json.loads(line)
            except Exception: continue
            p, t, ts = o.get('payload') or {}, o.get('type'), o.get('timestamp', '')
            if t == 'session_meta':
                if p.get('parent_thread_id') or p.get('forked_from_id'): return None, None
                cwd = cwd or p.get('cwd', '')
            elif t == 'compacted' or (t == 'event_msg' and p.get('type') == 'context_compacted'):
                recs.append({'type': 'user', 'timestamp': ts, 'isCompactSummary': True, 'message': {'content': ''}})
            elif t == 'response_item' and p.get('type') == 'message' and p.get('role') == 'user':
                blocks = [b for b in p.get('content') or [] if isinstance(b, dict)]
                texts = [b.get('text', '') for b in blocks if b.get('type') == 'input_text'
                         and not b.get('text', '').lstrip().startswith(CODEX_SKIP)]
                imgs = sum(1 for b in blocks if b.get('type') == 'input_image')
                injected = [b for b in blocks if b.get('type') == 'input_text' and b.get('text', '').lstrip().startswith('<subagent_notification')]
                if injected and not texts:
                    recs.append({'type': 'user', 'timestamp': ts, 'message': {'content': '<task-notification>'}})
                    continue
                for x in blocks:
                    m = re.match(r"\s*<skill>\s*<name>([^<]+)</name>", x.get('text', '') or '')
                    if m: recs.append({'type': 'assistant', 'timestamp': ts, 'message': {'content': [
                        {'type': 'tool_use', 'name': 'Skill', 'input': {'skill': m.group(1).strip()}}]}})
                if not texts and not imgs: continue
                content = [{'type': 'text', 'text': x} for x in texts] + [{'type': 'image'}] * imgs
                recs.append({'type': 'user', 'timestamp': ts, 'message': {'content': content}})
            elif t == 'response_item' and p.get('type') in CODEX_TOOLS:
                n = p.get('name', '') or p.get('type')
                blk = {'type': 'tool_use', 'name': 'AskUserQuestion' if n.startswith('request_user_input') else
                       ('Agent' if n in ('spawn_agent', 'spawn_subagent') else n)}
                recs.append({'type': 'assistant', 'timestamp': ts, 'message': {'content': [blk]}})
            elif t == 'response_item' and p.get('type') == 'message' and p.get('role') == 'assistant':
                txt = '\n'.join(b.get('text', '') for b in p.get('content') or [] if isinstance(b, dict))
                recs.append({'type': 'assistant', 'timestamp': ts, 'message': {'content': [{'type': 'text', 'text': txt}]}})
    return recs, cwd

def transcript_files(source, project):
    """Yield (session id, records) for each top-level session of the chosen agent(s)."""
    if source in ('claude', 'all'):
        for f in sorted(glob.glob(os.path.expanduser('~/.claude/projects/*/*.jsonl'))):
            if project and project not in os.path.basename(os.path.dirname(f)): continue
            recs = []
            with open(f, errors='replace') as transcript:
                for line in transcript:
                    try: recs.append(json.loads(line))
                    except Exception: pass
            yield os.path.basename(f)[:8], recs
    if source in ('codex', 'all'):
        for f in sorted(glob.glob(os.path.expanduser('~/.codex/sessions/**/rollout-*.jsonl'), recursive=True)):
            recs, cwd = codex_records(f)
            if recs is None or (project and project not in cwd): continue
            yield 'x' + os.path.basename(f)[:-6][-7:], recs

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True)
    ap.add_argument('--since', default=None, help='ISO date or Nd (e.g. 7d)')
    ap.add_argument('--project', default='', help='substring filter on project dir name')
    ap.add_argument('--state', default=None, help='JSON file to read last_run from and write this run to')
    ap.add_argument('--maxlen', type=int, default=400)
    ap.add_argument('--source', choices=('claude', 'codex', 'all'), default='claude',
                    help='which agent transcripts to read; Codex session ids start with x')
    a = ap.parse_args()
    since = parse_since(a.since)
    if a.state and not since and os.path.exists(a.state):
        since = json.loads(Path(a.state).read_text(encoding='utf-8')).get('last_run')

    rows, sessions = [], {}
    for sid, recs in transcript_files(a.source, a.project):
        prompts = []
        for i, o in enumerate(recs):
            if o.get('type') != 'user' or o.get('isSidechain') or o.get('isCompactSummary'): continue
            if (o.get('origin') or {}).get('kind') not in (None, 'human'): continue
            txt, imgs = prompt_text(o)
            if txt is None: continue
            ts = o.get('timestamp', '')
            if since and ts < since: continue
            if STOPPED in txt[:200]:
                if prompts: prompts[-1][5][0] = True   # previous turn was cut off
                continue
            if txt.lstrip().startswith(('<command-name', '<command-message')):
                m = CMD.search(txt)
                if not m: continue
                ma = CMD_ARGS.search(txt); args = (ma.group(1) if ma else '').strip()
                if not args and m.group(1).strip() not in ('refine',): continue   # bare /clear, /model, ...
                txt = f"/{m.group(1).strip()} {args}".strip()
            if txt.lstrip().startswith(SKIP_PREFIX): continue
            if txt.lstrip().startswith('Another Claude session sent a message:') and '<agent-message' in txt: continue
            if re.match(r"\s*\[\d+ prior /loop wakeups", txt) or re.match(r"\s*\[Request interrupted", txt): continue
            if txt.lstrip().startswith('# /'): continue   # slash-command body injected by the harness, not typed
            txt = PASTE.sub(lambda m: f"[PASTE {len(m.group(0))} chars]", txt)
            txt = SECRET.sub('[REDACTED]', txt)
            image_only = bool(re.fullmatch(r"\s*(\[Image[^\]]*\]\s*)+", txt)) or (imgs and not txt.strip())
            prompts.append((i, ts, txt, image_only, bool(PATH.search(txt)), [False]))
        if not prompts: continue
        sessions[sid] = {'n': len(prompts), 'tools': 0, 'compactions': sum(
            1 for o in recs if o.get('type') == 'user' and not o.get('isSidechain')
            and (not since or o.get('timestamp', '') >= since)
            and (o.get('isCompactSummary') or (
                isinstance((o.get('message') or {}).get('content'), str)
                and o['message']['content'].startswith('This session is being continued'))))}
        for k, (i, ts, txt, image_only, has_path, stopped) in enumerate(prompts):
            end = prompts[k + 1][0] if k + 1 < len(prompts) else len(recs)
            tools = agents = 0; asked = False; skills = set(); last_text = ''; bg = False
            for o in recs[i + 1:end]:
                # Work that a task notification or loop wakeup triggered is not this prompt's cost.
                if o.get('type') == 'user':
                    c = (o.get('message') or {}).get('content')
                    s = c if isinstance(c, str) else ''
                    if s.lstrip().startswith('<task-notification') or re.match(r"\s*\[\d+ prior /loop wakeups", s):
                        bg = True
                    continue
                if bg or o.get('type') != 'assistant': continue
                for b in (o.get('message') or {}).get('content', []) or []:
                    if not isinstance(b, dict): continue
                    if b.get('type') == 'tool_use':
                        tools += 1; n = b.get('name', '')
                        if n == 'AskUserQuestion': asked = True
                        if n == 'Agent': agents += 1
                        if n == 'Skill': skills.add(str((b.get('input') or {}).get('skill')))
                    elif b.get('type') == 'text': last_text = b.get('text', '')
            nxt = prompts[k + 1][2] if k + 1 < len(prompts) else ''
            sessions[sid]['tools'] += tools
            rows.append(dict(sid=sid, ts=ts[:16], len=len(txt), tools=tools, asked=asked, agents=agents,
                             skills=sorted(skills), corr_next=bool(CORR.match(nxt)), image_only=image_only,
                             run_next=bool(RUN.fullmatch(nxt)), stopped=stopped[0],
                             refine=txt.startswith(('/refine', '$refine')), bg=bg,
                             has_path=has_path, ends_q=last_text.strip().endswith('?'),
                             txt=txt.replace('\n', ' ⏎ ')[:a.maxlen]))

    n = len(rows) or 1
    lens = sorted(r['len'] for r in rows)
    def pct(x): return f"{x} ({100*x//n}%)"
    short_nopath = [r for r in rows if r['len'] < 60 and not r['has_path'] and not r['image_only']]
    stats = {
        'prompts': len(rows), 'sessions': len(sessions),
        'median_len': lens[len(lens)//2] if lens else 0,
        'image_only': sum(r['image_only'] for r in rows),
        'under_60': sum(r['len'] < 60 for r in rows),
        'with_path': sum(r['has_path'] for r in rows),
        'asked': sum(r['asked'] for r in rows),
        'corrections': sum(r['corr_next'] for r in rows),
        'compactions': sum(s['compactions'] for s in sessions.values()),
        'refine_prompts': sum(r['refine'] for r in rows),
        'refine_then_bare_run': sum(r['refine'] and r['run_next'] for r in rows),
        'classifier_stops': sum(r['stopped'] for r in rows),
        'bg_truncated': sum(r['bg'] for r in rows),
        'zero_tool_turns': sum(r['tools'] == 0 for r in rows),
        'avg_tools_short_nopath': round(sum(r['tools'] for r in short_nopath)/len(short_nopath), 1) if short_nopath else 0,
        'avg_tools_with_path': round(sum(r['tools'] for r in rows if r['has_path'])/max(1, sum(r['has_path'] for r in rows)), 1),
    }
    out = ['# Sessions']
    for s, v in sessions.items(): out.append(f"- {s} prompts={v['n']} tool_calls={v['tools']} compactions={v['compactions']}")
    out.append('\n# Numbers')
    out += [f"- total human prompts: {stats['prompts']}",
            f"- median prompt chars: {stats['median_len']}",
            f"- image-only prompts: {pct(stats['image_only'])}",
            f"- prompts under 60 chars: {pct(stats['under_60'])}",
            f"- prompts with a file path: {pct(stats['with_path'])}",
            f"- avg tool calls after a short prompt with no path: {stats['avg_tools_short_nopath']}",
            f"- avg tool calls after a prompt with a path: {stats['avg_tools_with_path']}",
            f"- structured clarifying questions by the agent: {stats['asked']}",
            f"- next prompt looked like a correction: {stats['corrections']}",
            f"- context compactions: {stats['compactions']}",
            f"- /refine prompts: {stats['refine_prompts']} (followed by a bare 'run it': {stats['refine_then_bare_run']})",
            f"- turns cut off by the safety classifier: {stats['classifier_stops']}",
            f"- turns whose tool count stops at a background notification (BG): {stats['bg_truncated']}",
            f"- chat-only turns (no tools): {pct(stats['zero_tool_turns'])}"]
    out.append('\n# Prompts (sid | time | chars | tools | flags | text)')
    for r in rows:
        fl = []
        if r['image_only']: fl.append('IMG')
        if r['has_path']: fl.append('PATH')
        if r['asked']: fl.append('ASKED')
        if r['ends_q']: fl.append('ENDS?')
        if r['corr_next']: fl.append('CORR-NEXT')
        if r['run_next']: fl.append('RUN-NEXT')
        if r['stopped']: fl.append('STOPPED')
        if r['bg']: fl.append('BG')
        if r['agents']: fl.append(f"agents={r['agents']}")
        if r['skills']: fl.append('skills=' + ','.join(r['skills']))
        out.append(f"{r['sid']} | {r['ts']} | {r['len']:5d} | {r['tools']:3d} | {' '.join(fl):24s} | {r['txt']}")
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text('\n'.join(out) + '\n', encoding='utf-8')
    if a.state:
        prev = json.loads(Path(a.state).read_text(encoding='utf-8')) if os.path.exists(a.state) else {}
        hist = prev.get('history', [])
        hist.append({'run': dt.datetime.now(dt.timezone.utc).isoformat(), 'since': since, **stats})
        Path(a.state).parent.mkdir(parents=True, exist_ok=True)
        Path(a.state).write_text(json.dumps({'last_run': dt.datetime.now(dt.timezone.utc).isoformat(), 'history': hist}, indent=1) + '\n', encoding='utf-8')
    print('\n'.join(out[len(sessions) + 1:len(sessions) + 18]))
    print(f"\nwrote {a.out} ({len(rows)} prompts)")

if __name__ == '__main__':
    main()
