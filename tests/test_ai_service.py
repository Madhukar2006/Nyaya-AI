import unittest
from types import SimpleNamespace
from unittest.mock import patch

import httpx

from services import ai_service
from services.legal_prompt import LEGAL_SYSTEM_PROMPT


def groq_error_response(status):
    request = httpx.Request('POST', 'https://api.groq.com/openai/v1/chat/completions')
    return httpx.Response(status, request=request)


def completion(content):
    return SimpleNamespace(choices=[SimpleNamespace(
        message=SimpleNamespace(content=content)
    )])


class GroqServiceTests(unittest.TestCase):
    def setUp(self):
        self.client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(
            create=unittest.mock.Mock(return_value=completion('A clear answer.'))
        )))
        self.client_patch = patch.object(ai_service, 'Groq', return_value=self.client)
        self.client_patch.start()
        self.key_patch = patch.object(ai_service.Config, 'GROQ_API_KEY', 'test-key')
        self.key_patch.start()
        self.addCleanup(self.client_patch.stop)
        self.addCleanup(self.key_patch.stop)

    def test_chat_sends_system_prompt_and_preserves_history(self):
        result, error = ai_service.get_ai_response(
            'What should I do next?',
            [{'role': 'user', 'content': 'My landlord kept my deposit.'},
             {'role': 'assistant', 'content': 'Keep your payment proof.'}],
        )
        self.assertEqual((result, error), ('A clear answer.', None))
        kwargs = self.client.chat.completions.create.call_args.kwargs
        self.assertEqual(kwargs['model'], ai_service.Config.GROQ_MODEL)
        self.assertEqual(kwargs['messages'][0], {'role': 'system', 'content': LEGAL_SYSTEM_PROMPT})
        self.assertEqual(kwargs['messages'][-2]['content'], 'Keep your payment proof.')
        self.assertEqual(kwargs['messages'][-1]['content'], 'What should I do next?')
        self.assertEqual(kwargs['max_completion_tokens'], 1500)

    def test_english_hindi_hinglish_and_long_scenario_are_forwarded(self):
        cases = [
            'What are my rights as a tenant?',
            'किरायेदार के रूप में मेरे अधिकार क्या हैं?',
            'Mera landlord deposit return nahi kar raha, main kya karun?',
            ('A detailed legal scenario about a rental dispute, notices, payment records, '
             'witnesses, repair requests, and the dates of each event. ' * 50),
        ]
        for question in cases:
            with self.subTest(question_length=len(question)):
                self.client.chat.completions.create.reset_mock()
                result, error = ai_service.get_ai_response(question, [])
                self.assertEqual(error, None)
                self.assertTrue(result)
                sent = self.client.chat.completions.create.call_args.kwargs['messages'][-1]['content']
                self.assertEqual(sent, question)

    def test_document_analysis_sends_extracted_pdf_and_docx_text(self):
        self.client.chat.completions.create.return_value = completion(
            '1. SUMMARY\nSummary text.\n2. IMPORTANT POINTS\n- Notice period.'
        )
        for file_kind, extracted_text in (
            ('PDF', 'PDF extracted tenancy clause and notice period.'),
            ('DOCX', 'DOCX extracted service agreement and payment terms.'),
        ):
            with self.subTest(file_kind=file_kind):
                result, error = ai_service.analyze_document(extracted_text)
                self.assertIsNone(error)
                self.assertEqual(result['summary'], 'Summary text.')
                sent = self.client.chat.completions.create.call_args.kwargs['messages']
                self.assertEqual(sent[0]['role'], 'system')
                self.assertIn(extracted_text, sent[1]['content'])

    def test_missing_api_key_returns_configuration_error(self):
        with patch.object(ai_service.Config, 'GROQ_API_KEY', None):
            result, error = ai_service.get_ai_response('Hello')
        self.assertIsNone(result)
        self.assertIn('GROQ_API_KEY', error)
        self.client.chat.completions.create.assert_not_called()

    def test_rate_limit_error_is_safe(self):
        self.client.chat.completions.create.side_effect = ai_service.RateLimitError(
            'rate limited', response=groq_error_response(429), body={'error': {'code': 'rate_limit_exceeded'}}
        )
        result, error = ai_service.get_ai_response('Hello')
        self.assertIsNone(result)
        self.assertIn('rate-limited', error)
        self.assertNotIn('rate limited', error)

    def test_invalid_api_key_error_is_safe(self):
        self.client.chat.completions.create.side_effect = ai_service.AuthenticationError(
            'secret-bearing internal message', response=groq_error_response(401), body=None
        )
        result, error = ai_service.get_ai_response('Hello')
        self.assertIsNone(result)
        self.assertIn('credentials were rejected', error)
        self.assertNotIn('secret-bearing', error)

    def test_context_length_error_is_explained(self):
        self.client.chat.completions.create.side_effect = ai_service.BadRequestError(
            'too long', response=groq_error_response(400),
            body={'error': {'code': 'context_length_exceeded'}},
        )
        result, error = ai_service.get_ai_response('Hello')
        self.assertIsNone(result)
        self.assertIn('too long', error)

    def test_timeout_and_server_errors_are_explained(self):
        cases = [
            (ai_service.APITimeoutError(httpx.Request('POST', 'https://api.groq.com')), 'too long'),
            (ai_service.InternalServerError(
                'server error', response=groq_error_response(503), body=None
            ), 'temporarily unavailable'),
            (ai_service.APIConnectionError(request=httpx.Request('POST', 'https://api.groq.com')),
             'Could not connect'),
        ]
        for exception, expected in cases:
            with self.subTest(exception=type(exception).__name__):
                self.client.chat.completions.create.side_effect = exception
                result, error = ai_service.get_ai_response('Hello')
                self.assertIsNone(result)
                self.assertIn(expected, error)

    def test_empty_completion_is_handled(self):
        self.client.chat.completions.create.return_value = completion('')
        result, error = ai_service.get_ai_response('Hello')
        self.assertIsNone(result)
        self.assertIn('empty response', error)


if __name__ == '__main__':
    unittest.main()
