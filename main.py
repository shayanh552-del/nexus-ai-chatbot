import os
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from langchain.agents import create_agent

# 1. Load environment variables (API Keys)
load_dotenv(override=True)
app = FastAPI()

# Enable CORS so Streamlit can easily talk to FastAPI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

chat_history = []

# 2. Define the exact structure we want the AI to return
class ResearchResponse(BaseModel):
    topic: str = Field(description="The main topic being researched")
    summary: str = Field(description="The summary answer to the query")
    sources: list[str] = Field(description="List of sources or URLs used")
    tools_used: list[str] = Field(description="List of tools utilized during research")

class ChatRequest(BaseModel):
    message: str
    
# 3. Set up the Google Gemini Model
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

# 4. Set up the Pydantic Parser to translate raw strings into our BaseModel
parser = PydanticOutputParser(pydantic_object=ResearchResponse)

# Extract the strict JSON schema formatting instructions that the parser expects
format_instructions = parser.get_format_instructions()

# 5. Create the System Prompt for our Agent
agent_system_prompt = f"""
You are a research assistant.
Give structured research responses.

You MUST wrap your final output exactly in this JSON format and provide no other text:
{format_instructions}
"""

# 6. Create the Agent using create_agent
agent = create_agent(
    model=llm,
    tools=[],  # You can append tools to this list later
    system_prompt=agent_system_prompt  
)

@app.post("/chat")
def chat(request: ChatRequest):
    global chat_history

    # Add user message to history
    chat_history.append(
        {
            "role": "user",
            "content": request.message
        }
    )

    # Send full history to AI
    response = agent.invoke(
        {
            "messages": chat_history
        }
    )

    try:
        raw_ai_text = response["messages"][-1].content

        # Add AI raw JSON text response to history
        chat_history.append(
            {
                "role": "assistant",
                "content": raw_ai_text
            }
        )

        # Parse the raw text into structured JSON before returning to client
        structured_response = parser.parse(raw_ai_text)
        return structured_response

    except Exception as e:
        return {
            "error": str(e)
        }