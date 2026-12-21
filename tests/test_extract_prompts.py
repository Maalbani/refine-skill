"""Offline regressions for transcript attribution and nonmutation."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'refine/scripts/extract_prompts.py'
spec = importlib.util.spec_from_file_location('extract_prompts', SCRIPT)
extractor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extractor)


def user(text, minute=0, **extra):
    return {'type': 'user', 'timestamp': f'2026-01-01T00:{minute:02d}:00Z',
            'message': {'content': text}, **extra}


class ExtractorTests(unittest.TestCase):
    def run_report(self, events, extra_args=()):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            transcript = root / 'abcdefgh-session.jsonl'
            transcript.write_text(''.join(json.dumps(e) + '\n' for e in events))
            original = transcript.read_bytes()
            output, state = root / 'reports/report.md', root / 'state/state.json'
            with patch.object(extractor.glob, 'glob', return_value=[str(transcript)]), \
                    patch.object(sys, 'argv', [str(SCRIPT), '--out', str(output),
                                              '--state', str(state), *extra_args]), \
                    contextlib.redirect_stdout(io.StringIO()):
                extractor.main()
            self.assertEqual(transcript.read_bytes(), original)
            return output.read_text(), json.loads(state.read_text())['history'][-1]

    def test_generated_messages_are_not_human_prompts(self):
        report, stats = self.run_report([
            user('Fix /data/users/demo/report.csv.'),
            user('Another Claude session sent a message:\n<agent-message>GENERATED REPORT</agent-message>', 1),
            user('GENERATED CHECKPOINT', 2, isCompactSummary=True),
            user('SIDECHAIN', 3, isSidechain=True),
            user('AUTOMATION', 4, origin={'kind': 'automation'}),
            user('[Request interrupted by user]', 5),
        ])
        self.assertEqual(stats['prompts'], 1)
        self.assertEqual(stats['with_path'], 1)
        self.assertEqual(stats['compactions'], 1)
        for text in ['GENERATED REPORT', 'GENERATED CHECKPOINT', 'SIDECHAIN', 'AUTOMATION']:
            self.assertNotIn(text, report)

    def test_path_signals_cover_common_workspaces(self):
        paths = ['/data/users/demo/a.csv', '/tmp/report.md', './src/main.py',
                 'src/main.py', r'C:\work\report.csv', '~/project/data.csv']
        _, stats = self.run_report([user('Inspect ' + p, i) for i, p in enumerate(paths)])
        self.assertEqual(stats['with_path'], len(paths))
        self.assertFalse(extractor.PATH.search('/refine improve the prompt'))
        self.assertFalse(extractor.PATH.search('https://example.org/docs/report.md'))

    def test_compactions_respect_the_requested_time_window(self):
        _, stats = self.run_report([
            user('OLD CHECKPOINT', 0, isCompactSummary=True),
            user('Fix the current report.', 2),
            user('NEW CHECKPOINT', 3, isCompactSummary=True),
        ], ['--since', '2026-01-01T00:01:00Z'])
        self.assertEqual(stats['prompts'], 1)
        self.assertEqual(stats['compactions'], 1)

    def test_filtering_redaction_and_correction_attribution(self):
        report, stats = self.run_report([
            user('Check sk-DEMOONLY123456789 <pasted_content>PRIVATE PASTE</pasted_content>'),
            {'type': 'assistant', 'message': {'content': [{'type': 'tool_use', 'name': 'Read'}]}},
            user([{'type': 'tool_result', 'content': 'PRIVATE TOOL OUTPUT'}], 1),
            user('<system-reminder>INJECTED</system-reminder>', 2),
            user('No, preserve both conditions.', 3),
            user('<command-name>/refine</command-name><command-args>fix the chart</command-args>', 4),
            user('run it', 5),
        ])
        self.assertEqual(stats['prompts'], 4)
        self.assertEqual(stats['corrections'], 1)
        self.assertEqual(stats['refine_then_bare_run'], 1)
        self.assertIn('[REDACTED]', report)
        self.assertIn('[PASTE ', report)
        for text in ['sk-DEMOONLY123456789', 'PRIVATE PASTE', 'PRIVATE TOOL OUTPUT', 'INJECTED']:
            self.assertNotIn(text, report)

    def test_approval_with_new_constraints_is_not_bare_approval(self):
        _, stats = self.run_report([
            user('/refine fix the chart'),
            user('run it, but keep both conditions', 1),
            user('/refine fix the labels', 2),
            user('run it pls', 3),
        ])
        self.assertEqual(stats['refine_then_bare_run'], 1)


class CodexTests(unittest.TestCase):
    def test_codex_rollout_keeps_typed_prompts_only(self):
        def item(payload, minute, kind='response_item'):
            return {'type': kind, 'timestamp': f'2026-01-01T00:{minute:02d}:00Z', 'payload': payload}
        def said(text, minute, role='user'):
            return item({'type': 'message', 'role': role, 'content': [{'type': 'input_text', 'text': text}]}, minute)
        events = [
            item({'id': 's1', 'cwd': '/work/proj'}, 0, 'session_meta'),
            said('# AGENTS.md instructions for /work/proj\nINJECTED RULES', 0),
            said('<environment_context>\nINJECTED ENV</environment_context>', 0),
            said('$refine make the figure better', 1),
            said('<skill>\n<name>refine</name>\nSKILL BODY</skill>', 1),
            item({'type': 'function_call', 'name': 'shell', 'arguments': '{}'}, 2),
            item({'type': 'function_call', 'name': 'request_user_input_async', 'arguments': '{}'}, 2),
            item({'type': 'function_call_output', 'output': 'PRIVATE TOOL OUTPUT'}, 2),
            said('run it', 3),
            item({'type': 'custom_tool_call', 'name': 'apply_patch'}, 4),
            item({}, 5, 'compacted'),
            said('No, keep both panels.', 6),
        ]
        sub = [item({'id': 's2', 'parent_thread_id': 's1', 'cwd': '/work/proj'}, 0, 'session_meta'),
               said('SUBAGENT BRIEF', 1)]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main_f, sub_f = root / 'rollout-main-0001.jsonl', root / 'rollout-sub-0002.jsonl'
            main_f.write_text(''.join(json.dumps(e) + '\n' for e in events))
            sub_f.write_text(''.join(json.dumps(e) + '\n' for e in sub))
            before = main_f.read_bytes()
            out, state = root / 'r.md', root / 's.json'
            with patch.object(extractor.glob, 'glob', side_effect=lambda pat, **k: [str(main_f), str(sub_f)] if '.codex' in pat else []), \
                    patch.object(sys, 'argv', [str(SCRIPT), '--out', str(out), '--state', str(state), '--source', 'codex']), \
                    contextlib.redirect_stdout(io.StringIO()):
                extractor.main()
            self.assertEqual(main_f.read_bytes(), before)
            report, stats = out.read_text(), json.loads(state.read_text())['history'][-1]
        self.assertEqual(stats['prompts'], 3)
        self.assertEqual(stats['refine_prompts'], 1)
        self.assertEqual(stats['refine_then_bare_run'], 1)
        self.assertEqual(stats['corrections'], 1)
        self.assertEqual(stats['compactions'], 1)
        self.assertEqual(stats['asked'], 1)
        self.assertIn('skills=refine', report)
        for text in ['INJECTED', 'SKILL BODY', 'PRIVATE TOOL OUTPUT', 'SUBAGENT BRIEF']:
            self.assertNotIn(text, report)


if __name__ == '__main__':
    unittest.main()
