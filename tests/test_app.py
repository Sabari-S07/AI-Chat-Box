import unittest
import app as chatbot

class ChatbotTests(unittest.TestCase):
    def setUp(self):
        chatbot.app.config["TESTING"] = True
        self.client = chatbot.app.test_client()

    def ask(self, message):
        return self.client.post("/api/chat", json={"message": message})

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_department_question(self):
        response = self.ask("Which departments are available?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Cardiology", response.json["reply"])

    def test_medical_advice_guardrail(self):
        response = self.ask("Which medicine should I take?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("cannot", response.json["reply"].lower())

    def test_empty_message(self):
        response = self.ask("")
        self.assertEqual(response.status_code, 400)

    def test_long_message(self):
        response = self.ask("x" * 1001)
        self.assertEqual(response.status_code, 413)

if __name__ == "__main__":
    unittest.main()
