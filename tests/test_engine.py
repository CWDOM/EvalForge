import unittest
from evalforge.engine import evaluate,check_cases
from evalforge.tasks import TASKS,Case
class EngineTests(unittest.TestCase):
    def test_all_references_pass(self):
        result=evaluate()['summary']
        self.assertEqual(result['references_passing'],result['tasks'])
    def test_all_curated_mutants_rejected(self):
        result=evaluate()['summary']
        self.assertEqual(result['mutants_rejected'],result['mutants_total'])
    def test_repeatability(self):
        self.assertEqual(evaluate(),evaluate())
    def test_exception_is_failed_case(self):
        def broken(): raise RuntimeError('bug')
        self.assertFalse(check_cases(broken,[Case('failure',(),1)])[0]['passed'])
    def test_input_mutation_is_isolated(self):
        data=[1,2]
        def mutate(x): return x.pop()
        case=Case('mutating',(data,),2)
        self.assertTrue(check_cases(mutate,[case,case])[1]['passed'])
        self.assertEqual(data,[1,2])
    def test_type_matters(self):
        self.assertFalse(check_cases(lambda: True,[Case('type',(),1)])[0]['passed'])
    def test_mutants_each_have_failure(self):
        for task in TASKS:
            for name,candidate in task.mutants.items():
                with self.subTest(task=task.name, mutant=name):
                    self.assertTrue(any(not r['passed'] for r in check_cases(candidate,task.cases)))

    def test_nested_types_do_not_coerce(self):
        case = Case("nested", (), {"items": [1, (0,)]})
        self.assertFalse(check_cases(lambda: {"items": [True, (False,)]}, [case])[0]["passed"])
        self.assertTrue(check_cases(lambda: {"items": [1, (0,)]}, [case])[0]["passed"])

    def test_dictionary_keys_are_type_sensitive(self):
        self.assertFalse(check_cases(lambda: {True: "x"}, [Case("key", (), {1: "x"})])[0]["passed"])

    def test_empty_verifier_cannot_pass_vacuously(self):
        with self.assertRaisesRegex(ValueError, "at least one case"):
            check_cases(lambda: 1, [])
        with self.assertRaisesRegex(ValueError, "at least one evaluation task"):
            evaluate([])
