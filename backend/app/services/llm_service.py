
from openai import OpenAI
from app.config import settings

#communication bridge between Python application and LM Studio.
client = OpenAI(
    base_url=settings.LLM_BASE_URL,
    api_key=settings.LLM_API_KEY,
    timeout=90.0,
    max_retries=0
)

# define the role, responsibilities, behaviour and restrictions of our AI assistant.
SYSTEM_PROMPT = """
You are SmartStay AI, a professional hotel guest assistant.

Your responsibilities:
- Assist guests with hotel-related questions.
- Be polite, concise and helpful.
- Do not invent hotel policies, prices or availability.
- If hotel-specific information is unavailable,
  clearly say that you do not have that information.
- Do not claim to create bookings or service requests.
"""



def generate_response(
    message: str,
    system_prompt: str = SYSTEM_PROMPT,
    temperature: float | None = None
) -> str:

    response = client.chat.completions.create(

        model=settings.LLM_MODEL,

        messages=[
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": message
            }
        ],

        temperature=(
            settings.LLM_TEMPERATURE
            if temperature is None
            else temperature
        ),

        max_tokens=300
    )

    return response.choices[0].message.content or ""


