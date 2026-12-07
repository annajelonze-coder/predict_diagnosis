#!/usr/bin/env python3

"""Unit-тесты нормализации и валидации признаков анамнеза."""

import unittest

from predict_diagnosis.constants import SYMPTOMS
from predict_diagnosis.validation import (
    normalize_symptoms,
    validate_patient,
    validate_patients,
)


class TestNormalizeSymptoms(unittest.TestCase):
    """Проверка нормализации словаря симптомов."""

    def test_missing_symptoms_default_zero(self):
        normalized = normalize_symptoms({"temperature": 3})
        expected = {"temperature": 3, "chest_pain": 0, "sore_throat": 0,
                    "cough": 0, "runny_nose": 0}
        self.assertEqual(normalized, expected)

    def test_none_gives_all_zero(self):
        normalized = normalize_symptoms(None)
        self.assertEqual(set(normalized), set(SYMPTOMS))
        self.assertTrue(all(value == 0 for value in normalized.values()))

    def test_integer_float_normalized_to_int(self):
        normalized = normalize_symptoms({"cough": 2.0})
        self.assertEqual(normalized["cough"], 2)
        self.assertIsInstance(normalized["cough"], int)

    def test_out_of_range_rejected(self):
        for value in (4, -1, 99):
            with self.assertRaises(ValueError):
                normalize_symptoms({"temperature": value})

    def test_string_value_rejected(self):
        with self.assertRaises(ValueError):
            normalize_symptoms({"cough": "сильный"})

    def test_bool_value_rejected(self):
        with self.assertRaises(ValueError):
            normalize_symptoms({"cough": True})

    def test_fractional_value_rejected(self):
        with self.assertRaises(ValueError):
            normalize_symptoms({"cough": 1.5})

    def test_symptoms_not_dict_rejected(self):
        with self.assertRaises(ValueError):
            normalize_symptoms([1, 2, 3])


class TestValidatePatients(unittest.TestCase):
    """Проверка валидации записей пациентов и списка в целом."""

    def test_valid_record_normalized(self):
        record = {"name": "Тест Т.Т.", "age": 30, "symptoms": {"temperature": 2}}
        patient, warnings = validate_patient(record)
        self.assertEqual(patient["name"], "Тест Т.Т.")
        self.assertEqual(patient["age"], 30)
        self.assertEqual(set(patient["symptoms"]), set(SYMPTOMS))
        self.assertEqual(warnings, [])

    def test_missing_name_gets_default(self):
        patient, _ = validate_patient({"symptoms": {"cough": 1}})
        self.assertEqual(patient["name"], "Не указан")

    def test_unknown_symptom_gives_warning(self):
        record = {"name": "Тест", "symptoms": {"temperature": 1, "headache": 2}}
        patient, warnings = validate_patient(record)
        self.assertEqual(len(warnings), 1)
        self.assertIn("headache", warnings[0])
        self.assertNotIn("headache", patient["symptoms"])

    def test_bad_age_rejected(self):
        for age in (-5, 200, "25", 3.5):
            with self.assertRaises(ValueError):
                validate_patient({"name": "Тест", "age": age})

    def test_invalid_record_skipped_with_problem(self):
        data = [
            {"name": "Хороший", "symptoms": {"temperature": 1}},
            {"name": "Плохой", "symptoms": {"temperature": 7}},
        ]
        patients, problems = validate_patients(data)
        self.assertEqual(len(patients), 1)
        self.assertEqual(patients[0]["name"], "Хороший")
        self.assertEqual(len(problems), 1)
        self.assertIn("№2", problems[0])

    def test_non_dict_record_skipped(self):
        patients, problems = validate_patients(["не пациент", 42])
        self.assertEqual(patients, [])
        self.assertEqual(len(problems), 2)

    def test_root_not_list_raises(self):
        with self.assertRaises(ValueError):
            validate_patients({"name": "Один пациент"})


if __name__ == "__main__":
    unittest.main()
