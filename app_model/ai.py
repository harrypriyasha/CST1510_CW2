"""
ai.py - Week 12: ask an AI model questions about your own data.

Groq (free tier) and OpenAI both use the `openai` library, so the code is the same.
Only the settings below change.
"""

from openai import OpenAI, OpenAIError

# ---- Settings ------------------------------------------------------------------

# Configure the AI provider, API endpoint and model used by the application.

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
    
    # Create a summary containing the dataset's row count and column names.
    summary = (
        f"The dataset contains {len(df)} rows.\n"
        f"Columns: {', '.join(df.columns)}\n\n")

    # Count the occurrences of each unique category in the text columns.
    for column in df.select_dtypes(include="object").columns:
        counts = df[column].value_counts()
        summary += f"\n{column} category counts:\n"

        # Add each category and its frequency to the dataset summary.
        for category, count in counts.items():
            summary += f"{category}: {count}\n"

    # Add all dataset records to the summary and return the completed text.
    summary += "\nComplete dataset:\n"
    summary += df.to_string(index=False)

    return summary

def make_client(api_key):
    """Create the AI client for the provider chosen above."""
    settings = AI_SETTINGS[AI_PROVIDER]
    return OpenAI(api_key=api_key, base_url=settings["base_url"])


def ask_ai(question, df, api_key=None, history=None, client=None):
    """Ask one question about the data. Returns the answer as text.

    history: the earlier chat, a list of {"role": ..., "content": ...} dictionaries.
    client:  can be passed in for testing, so no real network call is made.
    """
    
    # Check that an API key is available and create an AI client if needed.
    if client is None:
        if not api_key:
            return "No API key found. See the Ask AI page for how to add one."
        client = make_client(api_key)

    # Prepare the system instructions and dataset information for the AI.
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "system", "content": build_data_summary(df)},]
    
    # Add previous conversation messages to maintain context.
    messages += history or []
    
    # Add the user's latest question to the messages.
    messages.append({"role": "user", "content": question})

    try:
        # Send the prepared messages to the selected AI model.
        response = client.chat.completions.create(
            model=AI_SETTINGS[AI_PROVIDER]["model"],
            messages=messages,
            temperature=0.2,)
        
    except OpenAIError as error:
        return f"The AI service returned an error: {error}"
    return response.choices[0].message.content
