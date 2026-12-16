"""Pins tx_check.arguments: ICU argument names, not translated branch text."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))

from tx_check import arguments  # noqa: E402


class Arguments(unittest.TestCase):
    def test_simple_arguments(self):
        self.assertEqual(arguments("Container for {sample}"), {"sample"})
        self.assertEqual(arguments("{0} of {1}"), {"0", "1"})

    def test_plural_branch_text_is_not_an_argument(self):
        self.assertEqual(
            arguments("{0} {count, plural, one {sample} other {samples}} · {1}"),
            {"0", "count", "1"},
        )
        self.assertEqual(
            arguments("{0} {count, plural, one {specimen} other {specimens}} · {1}"),
            {"0", "count", "1"},
        )

    def test_arguments_nested_in_branches_count(self):
        self.assertEqual(
            arguments("{n, plural, =0 {none} one {# for {name}} other {# for {name}}}"),
            {"n", "name"},
        )
        self.assertEqual(
            arguments("Used by {tests, plural, one {# test} other {# tests}}{testNames} and "
                      "{samples, plural, one {# sample} other {# samples}}."),
            {"tests", "testNames", "samples"},
        )

    def test_renamed_argument_is_seen(self):
        self.assertNotEqual(arguments("Container for {sample}"), arguments("Récipient pour {specimen}"))

    def test_select_number_date_and_quotes(self):
        self.assertEqual(arguments("{g, select, male {he} other {they}}"), {"g"})
        self.assertEqual(arguments("{d, date, short} {v, number}"), {"d", "v"})
        self.assertEqual(arguments("It's '{literal}' and {x}"), {"x"})
        self.assertEqual(arguments(None), set())


if __name__ == "__main__":
    unittest.main()
