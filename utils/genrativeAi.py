import httpx

GEMINI_API_KEY = ""
GEMINI_URL = ""

async def get_ai_response(prompt: str, conversation_history: list) -> str:
    headers = {
        "Content-Type": "application/json",
        "X-goog-api-key": GEMINI_API_KEY
    }

    SYSTEM_PROMPT = """
    You are an ethical and helpful assistant. Always provide truthful, safe,
    and respectful responses. Avoid giving medical, legal, or unsafe advice.
    """
    final_prompt = SYSTEM_PROMPT + "\n"

    for msg in conversation_history:
        final_prompt += f'{msg["role"].capitalize()}: {msg["content"]}\n'

    final_prompt += f'User: {prompt}\n'

    payload = {
        "contents": [
            {"parts": [{"text": final_prompt}]}
        ]
    }

    async with httpx.AsyncClient() as client:
        try:
            response = await client.post(GEMINI_URL, headers=headers, json=payload)
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as e:
            print(f"HTTP error while calling Gemini API: {e}")
            return "Sorry, I could not generate a response."
        except Exception as e:
            print(f"Unexpected error: {e}")
            return "Sorry, I could not generate a response."

    try:
        candidates = data.get("candidates")
        if not candidates:
            return "Sorry, I could not generate a response."

        content = candidates[0].get("content")
        if not content or "parts" not in content or len(content["parts"]) == 0:
            return "Sorry, I could not generate a response."

        text = content["parts"][0].get("text", "").strip()
        return text or "Sorry, I could not generate a response."

    except (KeyError, IndexError, TypeError) as e:
        print(f"Error parsing Gemini API response: {e}")
        return "Sorry, I could not generate a response."
