import logging
import re

from groq import (
    APIConnectionError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    Groq,
    InternalServerError,
    PermissionDeniedError,
    RateLimitError,
)

from config import Config
from services.legal_prompt import build_legal_messages

logger = logging.getLogger(__name__)


def _get_client():
    if not Config.GROQ_API_KEY or Config.GROQ_API_KEY == 'your_groq_api_key':
        return None, 'GROQ_API_KEY is not configured. Add it to your environment.'
    return Groq(
        api_key=Config.GROQ_API_KEY,
        timeout=30.0,
        max_retries=1,
    ), None


def _is_context_length_error(exc):
    body = getattr(exc, 'body', None)
    if isinstance(body, dict):
        details = body.get('error', body)
        if isinstance(details, dict):
            detail = ' '.join(str(details.get(key, '')) for key in ('code', 'type', 'message'))
            if any(term in detail.lower() for term in ('context_length', 'too many tokens', 'maximum context')):
                return True
    return False


def _generate(messages, max_output_tokens, temperature):
    client, error = _get_client()
    if error:
        return None, error

    try:
        response = client.chat.completions.create(
            model=Config.GROQ_MODEL,
            messages=messages,
            max_completion_tokens=max_output_tokens,
            temperature=temperature,
        )
        answer = response.choices[0].message.content if response.choices else None
        if not answer:
            return None, 'The AI service returned an empty response. Please try again.'
        return answer, None
    except RateLimitError:
        logger.warning('Groq request rate-limited.')
        return None, 'The AI service is temporarily rate-limited. Please wait a moment and try again.'
    except (AuthenticationError, PermissionDeniedError):
        logger.warning('Groq rejected the server credentials or permissions.')
        return None, 'The Groq API credentials were rejected. Check the server environment settings.'
    except BadRequestError as exc:
        if _is_context_length_error(exc):
            return None, 'This conversation is too long for the AI service. Start a new chat or shorten the document.'
        logger.warning('Groq rejected an AI request (HTTP 400).')
        return None, 'The AI service could not process this request. Try shortening your message.'
    except APITimeoutError:
        logger.warning('Groq request timed out.')
        return None, 'The AI service took too long to respond. Please try again.'
    except InternalServerError:
        logger.warning('Groq returned a server error.')
        return None, 'The AI service is temporarily unavailable. Please try again in a moment.'
    except APIConnectionError:
        logger.warning('Could not connect to Groq.')
        return None, 'Could not connect to the AI service. Check the server connection and try again.'
    except APIStatusError as exc:
        logger.warning('Groq returned HTTP status %s.', exc.status_code)
        if exc.status_code == 429:
            return None, 'The AI service is temporarily rate-limited. Please wait a moment and try again.'
        if exc.status_code in (401, 403):
            return None, 'The Groq API credentials were rejected. Check the server environment settings.'
        if exc.status_code >= 500:
            return None, 'The AI service is temporarily unavailable. Please try again in a moment.'
        if exc.status_code == 400 and _is_context_length_error(exc):
            return None, 'This conversation is too long for the AI service. Start a new chat or shorten the document.'
        return None, 'The AI service could not process this request. Please try again.'
    except Exception as exc:
        logger.error('Unexpected Groq integration failure (%s).', type(exc).__name__)
        return None, 'The AI service is temporarily unavailable. Please try again in a moment.'


def get_ai_response(user_message, conversation_history=None):
    """Return (response_text, error_message) for a legal information question."""
    messages = build_legal_messages(user_message, conversation_history)
    return _generate(
        messages,
        max_output_tokens=1500,
        temperature=0.7,
    )


def analyze_document(document_text, analysis_type='full'):
    """Analyze extracted document text with Groq; return (result, error)."""
    analysis_type = analysis_type if analysis_type in {
        'full', 'summarize', 'simple', 'key_points', 'dates', 'legal_terms'
    } else 'full'
    text = (document_text or '')[:8000]

    if analysis_type == 'summarize':
        prompt = f'''Summarize this document in 3-5 clear, simple sentences. Focus on the main purpose and key obligations.

Document:
{text}

Note: This summary is for general informational purposes only, not legal advice.'''
    elif analysis_type == 'simple':
        prompt = f'''Explain this document in very simple language that anyone can understand, as if explaining to someone with no legal knowledge. What does it mean? What does it require? What rights and obligations does it create?

Document:
{text}

Note: This explanation is for general informational purposes only, not legal advice.'''
    elif analysis_type == 'key_points':
        prompt = f'''List the most important points in this document using clear bullet points (- prefix). Focus on key obligations, rights, conditions, and consequences.

Document:
{text}

Note: This analysis is for general informational purposes only, not legal advice.'''
    elif analysis_type == 'dates':
        prompt = f'''Identify and list all important dates, deadlines, and time periods mentioned in this document. For each, explain its significance clearly.

Document:
{text}

Note: This analysis is for general informational purposes only, not legal advice.'''
    elif analysis_type == 'legal_terms':
        prompt = f'''Identify all difficult or technical legal terms in this document and explain each one in simple, plain language.

Document:
{text}

Note: This explanation is for general informational purposes only, not legal advice.'''
    else:
        prompt = f'''Analyze this legal document and provide a structured analysis with these four sections:

1. SUMMARY
Provide a brief 2-3 sentence summary of this document.

2. IMPORTANT POINTS
List the key important points (use bullet points with - prefix).

3. POSSIBLE CONCERNS
List any potential legal concerns or issues (use bullet points with - prefix).

4. QUESTIONS TO ASK A LAWYER
List 3-5 specific questions a person should ask their lawyer about this document (use bullet points with - prefix).

Document text:
{text}

IMPORTANT: This analysis is for general informational purposes only and is not legal advice.'''
    answer, error = _generate(
        [
            {
                'role': 'system',
                'content': (
                    'You are a legal document analyzer. Provide clear, structured information in plain text. '
                    'Never fabricate legal citations, sections, or court cases. Always clarify that your analysis '
                    'is for informational purposes only.'
                ),
            },
            {'role': 'user', 'content': prompt},
        ],
        max_output_tokens=2000,
        temperature=0.5,
    )
    if error:
        return None, error
    if analysis_type == 'full':
        return _parse_document_analysis(answer), None
    return answer, None


def _parse_document_analysis(text):
    """Split a full-analysis response into the sections expected by the UI."""
    sections = {
        'summary': '',
        'important_points': '',
        'possible_concerns': '',
        'questions_for_lawyer': '',
    }
    markers = (
        ('SUMMARY', 'summary'),
        ('IMPORTANT POINTS', 'important_points'),
        ('POSSIBLE CONCERNS', 'possible_concerns'),
        ('QUESTIONS TO ASK A LAWYER', 'questions_for_lawyer'),
    )
    current = None
    lines = []
    for line in (text or '').splitlines():
        normalized = line.strip().upper().strip('#*_ ')
        normalized = re.sub(r'^\d+\s*[.)-]\s*', '', normalized).strip().rstrip(':').strip()
        matched = next((key for label, key in markers if normalized == label), None)
        if matched:
            if current:
                sections[current] = '\n'.join(lines).strip()
            current, lines = matched, []
        elif current and line.strip():
            lines.append(line)
    if current:
        sections[current] = '\n'.join(lines).strip()
    if not any(sections.values()):
        sections['summary'] = text or ''
    return sections
