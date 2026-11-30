"""
llm.py
------
All model setup in one place, so changing a model = changing one line.

Cost plan:
  fast_llm()   -> Groq (free tier): parsing, matching, critic
  writer_llm() -> OpenAI mini model: only tailor + cover letter

If Groq says a model name is deprecated, check Groq's model list
and update the name below.
"""
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_openai import ChatOpenAI

load_dotenv()


def fast_llm():
    return ChatGroq(model="openai/gpt-oss-120b", temperature=0)


def writer_llm():
    return ChatOpenAI(model="gpt-4o-mini", temperature=0.3)