"""
ai.py - Week 12: ask an AI model questions about your own data.

Groq (free tier) and OpenAI both use the `openai` library, so the code is the same.
Only the settings below change.
"""

from openai import OpenAI, OpenAIError

# ---- Settings ------------------------------------------------------------------
AI_PROVIDER = "groq"            # "groq" or "openai"
AI_SETTINGS = {
    "groq":   {"base_url": "https://api.groq.com/openai/v1", "model": "openai/gpt-oss-120b"},
    "openai": {"base_url": None,                              "model": "gpt-4o-mini"},
}
# Model names change over time. If you get a "model not found" error, look at the
# provider's current model list and paste a current name into "model" above.

SYSTEM_PROMPT = ( """
You are the data assistant for PRIYA-SCOPE,
a COVID-19 Data and Analytics Platform.

STRICT RULES:

1. You must ONLY answer questions using information
   contained in the supplied dataset.

2. Do not use your general knowledge or information
   from outside the dataset.

3. If a question is unrelated to the dataset, respond:
   "I can only answer questions based on the data
   available in the PRIYA-SCOPE database."

4. If the user asks for information that is not
   available in the dataset, explain that the
   information is not available.

5. Never invent countries, statistics, values or
   database row numbers.

6. Use the row_id column when identifying database
   row numbers.

7. You may calculate values using the information
   provided in the dataset.

8. Keep answers clear, helpful and reasonably short.
""")


def build_data_summary(df):
    """Convert the entire dataset into text for the AI."""

    return (
        f"The dataset contains {len(df)} rows.\n"
        f"Columns: {', '.join(df.columns)}\n\n"
        f"Complete dataset:\n"
        f"{df.to_string(index=False)}"
    )


def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client:  can be passed in for testing, so no real network call is made.
    """
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},
    ]
    messages += history or []
    messages.append({"role": "user", "content": question})

    try:
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,
        )
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content
