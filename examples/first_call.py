"""Крок 1: перший виклик LLM через API."""
import os

import anthropic
from dotenv import load_dotenv

load_dotenv()  # читає ключ з файлу .env

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=300,
    system="Класифікуй заявку клієнта: hot, warm або cold. Відповідай лише JSON.",
    messages=[
        {"role": "user", "content": "Хочу замовити CRM для 20 людей, бюджет 5000$"}
    ],
)

print(response.content[0].text)
print("Токени:", response.usage.input_tokens, "→", response.usage.output_tokens)
