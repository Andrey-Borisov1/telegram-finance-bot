from os import getenv
from pathlib import Path

from dotenv import load_dotenv
from pydantic import SecretStr

BASE_DIR = Path(__file__).parent.parent
load_dotenv(BASE_DIR / ".env") # закинет все что есть в .env в окружение, os взаимодействует с окружением. Также  пойдет от файла settings в app и в корень проекта за .env

class Settings:
    BOT_TOKEN: SecretStr = SecretStr(getenv('BOT_TOKEN'))
    DATABASE_URL: str = getenv('DATABASE_URL')


SETTINGS = Settings()