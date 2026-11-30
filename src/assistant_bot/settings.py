import os
from dotenv import load_dotenv

load_dotenv()


USER_NAME = os.getenv("USER_NAME", "Человек")
ASSISTANT_NAME = "Ада"
# погода по умолчанию: где я сейчас
CURRENT_CITY = os.getenv("CURRENT_CITY", "")

