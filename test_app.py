import unittest

import fitz

from app import ROOT, app, read_json


class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_questions(self):
        cases = read_json("questions.json")
        self.assertEqual(len(cases), 20)
        for case in cases:
            with self.subTest(question=case["question"]):
                response = self.client.post("/api/answer", json={"question": case["question"]})
                self.assertEqual(response.status_code, 200)
                result = response.get_json()
                if case["expected_answer_fragment"] is None:
                    self.assertIsNone(result["citation"])
                    self.assertIn("Nie znalazłam odpowiedzi", result["answer"])
                    continue
                citation = result["citation"]
                self.assertIsNotNone(citation)
                self.assertEqual([citation["document"], citation["page"]], case["expected"])
                self.assertIn(case["expected_answer_fragment"], result["answer"])
                with fitz.open(ROOT / "documents" / f'{citation["document"]}.pdf') as pdf:
                    page = pdf[citation["page"] - 1]
                    self.assertIn(citation["quote"], " ".join(page.get_text().split()))

    def test_routes_and_input(self):
        self.assertEqual(self.client.get("/").status_code, 200)
        with self.client.get("/documents/studia.pdf") as response:
            self.assertEqual(response.mimetype, "application/pdf")
        for value in ("", " " * 4, "a" * 401, 12):
            with self.subTest(value=value):
                self.assertEqual(self.client.post("/api/answer", json={"question": value}).status_code, 400)


if __name__ == "__main__":
    unittest.main()

