import os
import zipfile
from werkzeug.utils import secure_filename
from flask import current_app


def allowed_file(filename):
    """Check if file extension is allowed."""
    return bool(filename and '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS'])


def get_file_extension(filename):
    """Get lowercase file extension."""
    if '.' in filename:
        return filename.rsplit('.', 1)[1].lower()
    return ''


def save_uploaded_file(file):
    """Save uploaded file and return (filepath, filename)."""
    upload_folder = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_folder, exist_ok=True)
    filename = secure_filename(file.filename)
    if not filename or filename in ('.', '..'):
        raise ValueError('Invalid filename')
    # Prevent overwriting by adding a prefix if file exists
    base, ext = os.path.splitext(filename)
    filepath = os.path.join(upload_folder, filename)
    counter = 1
    while os.path.exists(filepath):
        filename = f"{base}_{counter}{ext}"
        filepath = os.path.join(upload_folder, filename)
        counter += 1
    file.save(filepath)
    return filepath, filename


def validate_file_content(filepath, extension):
    """Reject obvious extension spoofing and oversized extracted content."""
    if extension == 'pdf':
        with open(filepath, 'rb') as uploaded:
            if uploaded.read(5) != b'%PDF-':
                return 'This file does not appear to be a valid PDF.'
    elif extension == 'docx':
        try:
            with zipfile.ZipFile(filepath) as archive:
                infos = archive.infolist()
                total_size = sum(item.file_size for item in infos)
                names = {item.filename for item in infos}
                if len(infos) > 1000 or total_size > 20 * 1024 * 1024:
                    return 'This Word document is too complex to process safely.'
                if '[Content_Types].xml' not in names or 'word/document.xml' not in names:
                    return 'This file does not appear to be a valid Word document.'
        except (OSError, zipfile.BadZipFile):
            return 'This file does not appear to be a valid Word document.'
    return None


def extract_text(filepath, filename):
    """
    Extract text from a file based on its extension.
    Supports: PDF, DOCX, TXT, MD
    Returns (extracted_text, error_message)
    """
    ext = get_file_extension(filename)

    if ext == 'pdf':
        return _extract_from_pdf(filepath)
    elif ext == 'docx':
        return _extract_from_docx(filepath)
    elif ext in ('txt', 'md'):
        return _extract_from_text(filepath)
    else:
        return None, f"Unsupported file type: .{ext}"


def _extract_from_pdf(filepath):
    """Extract text from a PDF using pypdf."""
    try:
        from pypdf import PdfReader
        reader = PdfReader(filepath)
        if len(reader.pages) == 0:
            return None, 'The PDF appears to be empty.'
        if len(reader.pages) > 250:
            return None, 'This PDF has too many pages to process (maximum 250).'
        text_parts = []
        remaining_chars = 200000
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text[:remaining_chars])
                remaining_chars -= len(page_text)
                if remaining_chars <= 0:
                    break
        text = '\n'.join(text_parts)
        if not text.strip():
            return None, 'Could not extract text from this PDF. It may be a scanned image (no selectable text).'
        return text.strip(), None
    except ImportError:
        return None, 'PDF support requires the pypdf library. Please run: pip install pypdf'
    except Exception as e:
        return None, f'Error reading PDF: Could not process the file. Please ensure it is a valid PDF.'


def _extract_from_docx(filepath):
    """Extract text from a DOCX using python-docx."""
    try:
        from docx import Document
        doc = Document(filepath)
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Legal documents often keep key terms in tables; include cell text too.
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if cells:
                    paragraphs.append(' | '.join(cells))
        if not paragraphs:
            return None, 'The DOCX document appears to be empty or contains no readable text.'
        return '\n'.join(paragraphs).strip()[:200000], None
    except ImportError:
        return None, 'DOCX support requires python-docx. Please run: pip install python-docx'
    except Exception as e:
        return None, 'Error reading DOCX: Could not process the file. Please ensure it is a valid Word document.'


def _extract_from_text(filepath):
    """Extract text from TXT or MD files."""
    try:
        with open(filepath, 'r', encoding='utf-8', errors='replace') as f:
            text = f.read()
        if not text.strip():
            return None, 'The file appears to be empty.'
        return text.strip()[:200000], None
    except Exception as e:
        return None, 'Error reading file: Could not read the text file.'


def cleanup_file(filepath):
    """Delete a file after processing."""
    try:
        if filepath and os.path.exists(filepath):
            os.remove(filepath)
    except Exception:
        pass  # Silent fail — don't expose internal errors
