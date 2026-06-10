"""Quick connectivity check for the configured LLM endpoint.

Reads LLM_BASE_URL / LLM_API_KEY / LLM_MODEL from your .env (via llm_check),
sends one tiny prompt, and prints the reply. Run:

    python smoke_test_llm.py
"""

import llm_check


def main():
    print(f"Base URL : {llm_check.BASE_URL}")
    print(f"Model    : {llm_check.MODEL}")
    print(f"Key set  : {'yes' if llm_check.API_KEY else 'no'}")
    print("Pinging…")
    resp = llm_check.client.chat.completions.create(
        model=llm_check.MODEL,
        messages=[{"role": "user", "content": "Reply with the single word: pong"}],
        temperature=0,
    )
    print("Reply    :", resp.choices[0].message.content.strip())


if __name__ == "__main__":
    main()
