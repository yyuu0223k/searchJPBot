import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_proposal(description):
    prompt = f"""
Follow is the job description.
"
{description}
"

"""
    resp = client.chat.completions.create(
        model="gpt-4o-mini",  # or another supported model
        messages=[{"role": "user", "content": prompt}],
        max_tokens=3000
    )
    return resp.choices[0].message.content.strip()
