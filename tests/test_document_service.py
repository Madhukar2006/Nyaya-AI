import os
import tempfile
import unittest

from flask import Flask

from services import document_service


class DocumentServiceTests(unittest.TestCase):
    def setUp(self):
        app = Flask(__name__)
        app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'docx', 'txt', 'md'}
        self.ctx = app.app_context()
        self.ctx.push()
        self.addCleanup(self.ctx.pop)
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def write(self, name, content, mode='w'):
        path = os.path.join(self.tmp.name, name)
        with open(path, mode) as f:
            f.write(content)
        return path

    def test_allowed_file_checks_extension_case_insensitively(self):
        self.assertTrue(document_service.allowed_file('notice.PDF'))
        self.assertTrue(document_service.allowed_file('notes.md'))
        self.assertFalse(document_service.allowed_file('script.exe'))
        self.assertFalse(document_service.allowed_file('noextension'))
        self.assertFalse(document_service.allowed_file(''))

    def test_spoofed_pdf_is_rejected(self):
        path = self.write('fake.pdf', 'not a pdf')
        self.assertIsNotNone(document_service.validate_file_content(path, 'pdf'))

    def test_real_pdf_header_passes(self):
        path = self.write('real.pdf', b'%PDF-1.7 rest', 'wb')
        self.assertIsNone(document_service.validate_file_content(path, 'pdf'))

    def test_text_extraction_and_empty_file(self):
        path = self.write('note.txt', '  Rental agreement terms.  ')
        text, error = document_service.extract_text(path, 'note.txt')
        self.assertEqual((text, error), ('Rental agreement terms.', None))

        empty = self.write('empty.txt', '   ')
        text, error = document_service.extract_text(empty, 'empty.txt')
        self.assertIsNone(text)
        self.assertIn('empty', error)

    def test_unsupported_type_reports_error(self):
        path = self.write('data.csv', 'a,b')
        text, error = document_service.extract_text(path, 'data.csv')
        self.assertIsNone(text)
        self.assertIn('Unsupported', error)


if __name__ == '__main__':
    unittest.main()
