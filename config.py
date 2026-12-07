import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    APP_ENV = os.getenv('APP_ENV', 'development').lower()
    SECRET_KEY = os.getenv('SECRET_KEY')
    if not SECRET_KEY:
        if APP_ENV == 'production':
            raise RuntimeError('SECRET_KEY must be set when APP_ENV=production.')
        SECRET_KEY = 'dev-only-change-before-deploy'

    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    GROQ_MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')
    DATA_DIR = os.path.abspath(os.getenv(
        'NYAYAAI_DATA_DIR', os.path.join(os.path.dirname(__file__), 'database')
    ))
    DATABASE_PATH = os.path.abspath(os.getenv(
        'DATABASE_PATH', os.path.join(DATA_DIR, 'nyayaai.db')
    ))
    UPLOAD_FOLDER = os.path.abspath(os.getenv(
        'UPLOAD_FOLDER', os.path.join(os.path.dirname(__file__), 'uploads')
    ))
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10MB max file size
    ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'md'}
    DEBUG = APP_ENV != 'production'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    SESSION_COOKIE_SECURE = APP_ENV == 'production'
