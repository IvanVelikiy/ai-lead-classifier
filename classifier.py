"""Крок 2: функція, яка класифікує заявку і повертає чистий словник."""
import json
import os

import anthropic
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

MODEL = "claude-sonnet-5-5"
ALLOWED = {"hot", "warm", "cold"}

SYSTEM_PROMPT = (
    "Ти асистент відділу продажів. Класифікуй заявку клієнта як hot, warm або cold. "
    'Відповідай ТІЛЬКИ JSON без пояснень: {"classification": "...", "reason": "..."}'
)


def clean_json(text: str) -> str:
    """Прибирає ```json ... ``` навколо відповіді моделі."""
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
    return text.strip()


def classify_lead(message: str) -> dict:
    response = client.messages.create(
        model=MODEL,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": message}],
    )
    # Відповідь може починатися з блоку "thinking", тому беремо лише текстові блоки
    raw = "".join(b.text for b in response.content if b.type == "text")
    if not raw:
        raise ValueError("Модель не повернула текстової відповіді")

    try:
        data = json.loads(clean_json(raw))
    except json.JSONDecodeError as e:
        raise ValueError(f"Модель повернула не JSON: {raw!r}") from e

    if data.get("classification") not in ALLOWED:
        raise ValueError(f"Недопустиме значення: {data!r}")
    return data


if __name__ == "__main__":
    tests = [
        "Хочу замовити CRM для 20 людей, бюджет 5000$, запуск у січні",
        "Цікаво, скільки приблизно коштує автоматизація? Просто дивлюсь варіанти.",
        "Привіт, просто тест форми",
    ]
    for t in tests:
        print(t)
        print("  →", classify_lead(t))
