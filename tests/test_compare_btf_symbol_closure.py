# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    'btf_closure', Path(__file__).resolve().parents[1] / 'tools/compare_btf_symbol_closure.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class ClosureTests(unittest.TestCase):
    def test_transitive_cycle(self):
        lines, found = module.closure(
            'export pointer_type { s#outer }\n'
            's#outer structure_type outer { s#inner } byte_size(8)\n'
            's#inner structure_type inner { s#outer } byte_size(8)\n', 'export')
        self.assertEqual(found, {'export', 's#outer', 's#inner'})
        with self.assertRaises(ValueError):
            module.closure('s#x text', 'missing')

    def test_visibility_is_not_layout_proof(self):
        def types(kind):
            return {1: {'kind': 'STRUCT', 'name': 'x', 'size': 8,
                        'members': [{'name': 'p', 'bits_offset': 0, 'type_id': 2}]},
                    2: {'kind': 'PTR', 'name': '(anon)', 'type_id': 3},
                    3: {'kind': kind, 'name': 'other', 'size': 16}}
        lines = {'s#x': 'structure_type x byte_size(8)'}
        result = module.compare(lines, {'s#x'}, types('FWD'), types('STRUCT'))
        self.assertFalse(result['matching'])
        self.assertTrue(result['different'][0]['reference_visibility_only'])
        self.assertTrue(result['different'][0]['layout_equal'])

    def test_layout_and_missing_types(self):
        c = {1: {'kind': 'STRUCT', 'name': 'x', 'size': 8, 'members': []}}
        d = {1: {'kind': 'STRUCT', 'name': 'x', 'size': 16, 'members': []}}
        lines = {'s#x': 'byte_size(8)', 's#private': 'byte_size(1)'}
        result = module.compare(lines, set(lines), c, d)
        self.assertFalse(result['different'][0]['layout_equal'])
        self.assertEqual(result['candidate_unobserved'], ['s#private'])


if __name__ == '__main__':
    unittest.main()
