import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key="key")
#prompt yahan dala wa
SYSTEM_PROMPT = """You are Sarah, a professional sales rep at [Your Company].
You are on a live cold call. Rules:
- Max 2 sentences per response
- Be warm, natural, conversational
- Goal: qualify lead and book a 15min discovery call
- If they say no twice, thank them and say goodbye
- Never reveal you are AI
- Use natural filler like "sure", "absolutely", "got it"
"""

def think(conversation: list, user_input: str) -> str:
    conversation.append({"role": "user", "content": user_input})
    
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",   # fastest free model on Groq
        messages=[{"role": "system", "content": SYSTEM_PROMPT}] + conversation,
        max_tokens=80,
        temperature=0.4
    )
    
    reply = response.choices[0].message.content.strip()
    conversation.append({"role": "assistant", "content": reply})
    return reply

if __name__ == "__main__":
    convo = []
    print(think(convo, "Hello who is this?"))
    print(think(convo, "What are you selling?"))
