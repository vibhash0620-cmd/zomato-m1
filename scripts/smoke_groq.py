"""One-off smoke test: can we reach Groq with project config?"""

from __future__ import annotations

from openai import OpenAI

from src.config import settings


def main() -> None:
    print("base_url:", settings.llm_base_url)
    print("model:", settings.llm_model)
    print("key_present:", bool(settings.llm_api_key))
    if settings.llm_api_key:
        print("key_prefix:", f"{settings.llm_api_key[:7]}...")
    else:
        raise SystemExit("No API key loaded from .env (LLM_API_KEY or GROQ_API_KEY)")

    client = OpenAI(api_key=settings.llm_api_key, base_url=settings.llm_base_url)
    resp = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {"role": "system", "content": "Reply briefly."},
            {
                "role": "user",
                "content": "Reply with exactly: groq-ok",
            },
        ],
        temperature=0.2,
        max_tokens=32,
    )
    content = resp.choices[0].message.content
    print("status: ok")
    print("model_used:", resp.model)
    print("reply:", content)


if __name__ == "__main__":
    main()
