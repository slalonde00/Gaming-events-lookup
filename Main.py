from fastapi import FastAPI, HTTPException
from schemas import ChatRequest, ChatResponse
from database import DatabaseManager
from tools import ChatbotTools
from llm_service import LocalLLMService

app = FastAPI(title="Laval & Montreal Local AI Gaming Event Chatbot")

# Initialize classes
db_manager = DatabaseManager()
chatbot_tools = ChatbotTools(db_manager)
llm_service = LocalLLMService(chatbot_tools)


@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(req: ChatRequest):
    try:
        reply = llm_service.process_message(req.user_id, req.message)
        return ChatResponse(reply=reply)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Local AI Error: {str(e)}")


@app.get("/bookings")
def view_bookings():
    return {"bookings": db_manager.get_all_bookings()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
