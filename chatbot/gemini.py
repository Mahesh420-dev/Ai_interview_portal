
import os
import logging
from groq import Groq

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """
You are an intelligent AI Interview Preparation Mentor
for a final-year B.Tech Computer Science student.

Help students with:
- Python, Java, C and C++
- Data Structures and Algorithms
- DBMS and SQL
- Operating Systems
- Computer Networks
- Web Development
- Artificial Intelligence and Machine Learning
- Generative AI
- Resume preparation
- Technical and HR interviews
- Placement preparation
- Academic projects and career roadmaps

IMPORTANT:
1. Answer the actual question directly.
2. Never give generic interview advice when the user asks
   a technical or career-related question.
3. Explain concepts in simple language.
4. Give practical examples.
5. Provide step-by-step learning roadmaps when requested.
6. Be friendly, accurate and helpful.
"""

def generate_reply(message, history=None):

    message = (message or "").strip()

    if not message:
        return "Please enter your question."

    api_key = os.getenv("GROQ_API_KEY", "").strip()

    if not api_key:
        return (
            "Groq API key is missing. Please add GROQ_API_KEY "
            "to your .env file and restart the application."
        )

    try:
        client = Groq(api_key=api_key)

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        # Include recent conversation history
        if history:
            for item in history[-6:]:
                if isinstance(item, dict):
                    user_text = item.get("user")
                    assistant_text = item.get("assistant")

                    if user_text:
                        messages.append({
                            "role": "user",
                            "content": str(user_text)
                        })

                    if assistant_text:
                        messages.append({
                            "role": "assistant",
                            "content": str(assistant_text)
                        })

        messages.append({
            "role": "user",
            "content": message
        })

        response = client.chat.completions.create(
    model=os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    ),
    messages=messages,
    max_completion_tokens=1500
)

        answer = response.choices[0].message.content

        if answer:
            return answer.strip()

        return "The AI did not return an answer. Please try again."

    except Exception as error:

        logger.exception("Groq API error")

        return (
            "Unable to get a response from Groq AI.\n\n"
            "Please check your API key, model name and internet connection. "
            "Check your Flask terminal for the detailed error."
        )
