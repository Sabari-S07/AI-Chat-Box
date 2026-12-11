import unittest
import app as chatbot

class ChatbotTests(unittest.TestCase):
    def setUp(self):
        chatbot.app.config["TESTING"] = True
        chatbot.requests_by_ip.clear()
        self.client = chatbot.app.test_client()

    def ask(self, message, language="en"):
        return self.client.post("/api/chat", json={"message": message, "language": language})

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "ok")

    def test_department_question(self):
        chatbot.client = None
        response = self.ask("Which departments are available?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Cardiology", response.json["reply"])

    def test_tamil_greeting(self):
        response = self.ask("வணக்கம்", "ta")
        self.assertEqual(response.status_code, 200)
        self.assertIn("வணக்கம்", response.json["reply"])

    def test_medical_advice_guardrail(self):
        response = self.ask("Which medicine should I take?")
        self.assertEqual(response.status_code, 200)
        self.assertIn("cannot diagnose", response.json["reply"].lower())

    def test_emergency_guardrail(self):
        response = self.ask("I have chest pain")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["mode"], "safety")
        self.assertIn("emergency", response.json["reply"].lower())

    def test_empty_message(self):
        self.assertEqual(self.ask("").status_code, 400)

    def test_invalid_payload(self):
        response = self.client.post("/api/chat", data="not-json", content_type="text/plain")
        self.assertEqual(response.status_code, 400)

    def test_long_message(self):
        self.assertEqual(self.ask("x" * 1001).status_code, 413)

if __name__ == "__main__":
    unittest.main()
