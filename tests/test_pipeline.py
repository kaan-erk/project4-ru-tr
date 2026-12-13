"""Synthetic regression checks only; fixtures are not experiment evidence."""
import json
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from common import read_csv, validate_rows, write_csv, write_json
from checkpoint import FIELDS, restore, save


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def command(self, script, *args, ok=True):
        result = subprocess.run([sys.executable, str(ROOT / 'src' / script), *map(str, args)],
                                capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(result.returncode == 0, ok, result.stdout + result.stderr)
        return result

    def translations(self):
        rows = [dict(id=str(i), direction='rus_Cyrl->tur_Latn', source='source',
                     reference='reference text', direct='reference text',
                     english_pivot='English', pivot='other text') for i in range(3)]
        path = self.folder / 'translations.csv'
        write_csv(path, rows, FIELDS)
        return path, rows

    def test_empty_duplicate_ids_and_mixed_directions(self):
        for rows in ([], [{'id': ''}], [{'id': ' '}], [{'id': '1'}, {'id': '1'}]):
            with self.assertRaises(ValueError):
                validate_rows(rows)
        with self.assertRaises(ValueError):
            validate_rows([{'id': '1', 'direction': 'rus_Cyrl->tur_Latn'},
                           {'id': '2', 'direction': 'tur_Latn->rus_Cyrl'}], single_direction=True)
        with self.assertRaises(ValueError):
            validate_rows([{'id': '1', 'source': ' '}], ('source',))

    def test_resume_rejects_input_changes_and_reordered_rows(self):
        output, rows = self.translations()
        expected = dict(input_count=3, input_sha256='frozen', direction=rows[0]['direction'])
        write_json(str(output) + '.run.json', expected)
        source = [dict(id=r['id'], source_ru=r['source'], reference_tr=r['reference']) for r in rows]
        completed, _ = restore(output, expected, source, 'source_ru', 'reference_tr')
        self.assertEqual(len(completed), 3)
        with self.assertRaises(ValueError):
            restore(output, dict(expected, input_sha256='changed'), source, 'source_ru', 'reference_tr')
        with self.assertRaises(ValueError):
            restore(output, expected, list(reversed(source)), 'source_ru', 'reference_tr')
        rows[0]['direct'] = ' '
        write_csv(output, rows, FIELDS)
        with self.assertRaises(ValueError):
            restore(output, expected, source, 'source_ru', 'reference_tr')

    def test_partial_checkpoint_cannot_be_scored(self):
        path, rows = self.translations()
        save(path, rows[:1], dict(input_count=3))
        self.command('evaluate.py', '--input', path, '--out', self.folder / 'metrics.json', ok=False)
        self.assertFalse((self.folder / 'metrics.json').exists())
        self.command('prepare_judge.py', '--input', path, '--out-prefix', self.folder / 'judge', ok=False)
        self.assertFalse((self.folder / 'judge_secret_mapping.csv').exists())

    def test_empty_model_outputs_are_flagged_and_retained_in_corpus(self):
        path, rows = self.translations()
        for field in ('direct', 'english_pivot', 'pivot'):
            rows[0][field] = ''
        expected = dict(input_count=3, direction=rows[0]['direction'])
        metadata = dict(expected, empty_output_hits=[dict(id='0', stage=field)
                        for field in ('direct', 'english_pivot', 'pivot')])
        save(path, rows, metadata)
        source = [dict(id=r['id'], source_ru=r['source'], reference_tr=r['reference']) for r in rows]
        restored, _ = restore(path, expected, source, 'source_ru', 'reference_tr')
        self.assertEqual(len(restored), 3)
        metrics = self.folder / 'empty_metrics.json'
        self.command('evaluate.py', '--input', path, '--out', metrics)
        result = json.loads(metrics.read_text(encoding='utf-8'))
        self.assertEqual(result['count'], 3)
        self.assertEqual(result['empty_prediction_counts'], {'direct': 1, 'pivot': 1})
        self.command('prepare_judge.py', '--input', path, '--out-prefix', self.folder / 'empty_judge')

    def test_three_round_unblinding_abstention_and_undefined_kappa(self):
        path, _ = self.translations()
        prefix = str(self.folder / 'judge')
        self.command('prepare_judge.py', '--input', path, '--out-prefix', prefix)
        mappings = read_csv(prefix + '_secret_mapping.csv')
        for number in (1, 2, 3):
            target = prefix + f'_round{number}.csv'
            rows = read_csv(target)
            for row, mapping in zip(rows, mappings):
                row['choice'] = 'A' if mapping[f'round{number}_A'] == 'direct' else 'B'
                row['evidence'] = 'Synthetic fixture, not a real judgment'
            write_csv(target, rows, rows[0].keys())
        target = prefix + '_human_blind.csv'
        rows = read_csv(target)
        for row, mapping in zip(rows, mappings):
            row['human_choice'] = 'A' if mapping['round1_A'] == 'direct' else 'B'
        rows[-1]['human_choice'] = 'review'
        write_csv(target, rows, rows[0].keys())
        before = Path(target).read_bytes()
        self.command('prepare_judge.py', '--input', path, '--out-prefix', prefix, ok=False)
        self.assertEqual(Path(target).read_bytes(), before)
        result_path = self.folder / 'calibration.json'
        self.command('calibrate.py', '--translations', path, '--prefix', prefix, '--out', result_path)
        result = json.loads(result_path.read_text(encoding='utf-8'))
        self.assertEqual(result['joint_decisions'], 2)
        self.assertEqual(result['swap_conflicts'], 0)
        self.assertEqual(result['reference_round_conflicts'], 0)
        self.assertEqual(result['agreement_on_joint_decisions'], 1)
        self.assertIsNone(result['cohen_kappa_on_joint_decisions'])
        self.assertNotIn('NaN', result_path.read_text(encoding='utf-8'))
        details = read_csv(str(result_path) + '.items.csv')
        self.assertEqual(details[-1]['human_disagreement'], '')
        summary = self.folder / 'judge_summary.json'
        self.command('judge_summary.py', '--translations', path, '--prefix', prefix, '--out', summary)
        summary_data = json.loads(summary.read_text(encoding='utf-8'))
        self.assertEqual(summary_data['round2']['direct'], 3)
        self.assertEqual(summary_data['swap_conflicts'], 0)
        self.assertIsNone(summary_data['cohen_kappa'])

    def test_json_rejects_nan_without_destroying_previous_file(self):
        path = self.folder / 'data.json'
        write_json(path, {'valid': True})
        with self.assertRaises(ValueError):
            write_json(path, {'bad': float('nan')})
        self.assertEqual(json.loads(path.read_text()), {'valid': True})

    def test_conflict_queue_counts_unique_items_and_preserves_real_adjudication(self):
        path, _ = self.translations()
        items = self.folder / 'items.csv'
        write_csv(items, [dict(id='0', round1='direct', round2='pivot', round3='pivot'),
                          dict(id='1', round1='tie', round2='tie', round3='direct'),
                          dict(id='2', round1='pivot', round2='pivot', round3='pivot')],
                  ['id', 'round1', 'round2', 'round3'])
        prefix = str(self.folder / 'conflicts')
        self.command('prepare_conflicts.py', '--translations', path, '--items', items, '--out-prefix', prefix)
        summary = json.loads(Path(prefix + '.json').read_text(encoding='utf-8'))
        self.assertEqual(summary['swap_conflicts'], 1)
        self.assertEqual(summary['reference_round_conflicts'], 2)
        self.assertEqual(summary['overlap'], 1)
        self.assertEqual(summary['unique_conflict_items'], 2)
        self.assertEqual(summary['independently_human_reviewed'], 0)
        rows = read_csv(prefix + '.csv')
        self.assertTrue(all(not r['human_adjudication'] for r in rows))
        rows[0]['human_adjudication'] = 'fixture: human record must be preserved'
        write_csv(prefix + '.csv', rows, rows[0].keys())
        before = Path(prefix + '.csv').read_bytes()
        self.command('prepare_conflicts.py', '--translations', path, '--items', items, '--out-prefix', prefix, ok=False)
        self.assertEqual(Path(prefix + '.csv').read_bytes(), before)

    def test_frozen_dataset_is_reused_and_tampering_rejected(self):
        folder = self.folder / 'flores'
        manifest = dict(repository='openlanguagedata/flores_plus', revision='frozen')
        for split, count in (('dev', 997), ('devtest', 1012)):
            rows = [dict(id=f'{split}-{i}', split=split, source_ru='source', reference_tr='reference')
                    for i in range(count)]
            path = folder / f'{split}.csv'
            write_csv(path, rows, rows[0].keys())
            manifest[f'sha256_{split}_csv'] = hashlib.sha256(path.read_bytes()).hexdigest()
        write_json(folder / 'manifest.json', manifest)
        self.command('prepare_flores.py', '--out', folder)
        self.command('prepare_flores.py', '--out', folder, '--revision', 'changed', ok=False)
        path.write_text(path.read_text(encoding='utf-8') + '\n', encoding='utf-8')
        self.command('prepare_flores.py', '--out', folder, ok=False)

    def test_metric_report_rejects_stale_scores(self):
        path, rows = self.translations()
        save(path, rows, dict(input_count=3, checkpoint='synthetic fixture', revision='fixture',
                            input_sha256='fixture', date_utc='fixture', device='fixture', num_beams=4,
                            max_new_tokens=512))
        metrics = self.folder / 'metrics.json'
        report = self.folder / 'report.md'
        self.command('evaluate.py', '--input', path, '--out', metrics)
        self.command('report.py', '--translations', path, '--metrics', metrics,
                     '--out', report, '--diagnostic')
        self.assertIn('not FLORES+ benchmark results', report.read_text(encoding='utf-8'))
        rows[0]['direct'] = 'changed'
        write_csv(path, rows, FIELDS)
        self.command('report.py', '--translations', path, '--metrics', metrics,
                     '--out', report, ok=False)

    def test_review_sample_is_frozen_and_bound_to_source(self):
        path, rows = self.translations()
        source = self.folder / 'source.csv'
        write_csv(source, [dict(id=r['id'], source_ru=r['source'], reference_tr=r['reference'])
                           for r in rows], ['id', 'source_ru', 'reference_tr'])
        ids = self.folder / 'ids.json'
        self.command('freeze_sample.py', '--input', source, '--out', ids, '--size', 2)
        self.command('freeze_sample.py', '--input', source, '--out', ids, '--size', 2)
        self.command('freeze_sample.py', '--input', source, '--out', ids, '--size', 1, ok=False)
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        save(path, rows, dict(input_count=3, input_sha256=digest))
        prefix = str(self.folder / 'sample')
        self.command('prepare_judge.py', '--input', path, '--out-prefix', prefix, '--ids-file', ids)
        self.assertEqual(len(read_csv(prefix + '_human_blind.csv')), 2)
        protocol = json.loads(Path(prefix + '_protocol.json').read_text(encoding='utf-8'))
        self.assertEqual(protocol['population'], 3)
        self.assertEqual(protocol['reviewed_items'], 2)
        selection = json.loads(ids.read_text(encoding='utf-8'))
        selection['input_sha256'] = 'changed'
        write_json(ids, selection)
        self.command('prepare_judge.py', '--input', path, '--out-prefix', self.folder / 'bad',
                     '--ids-file', ids, ok=False)


if __name__ == '__main__':
    unittest.main()
