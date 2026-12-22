from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from agent.run import ModelBusyError, run_agent

app = FastAPI()


class ChatRequest(BaseModel):
    message: str = Field(min_length=1)


class ChatResponse(BaseModel):
    reply: str


# The page sends a message. We run the agent and send back its reply.
@app.post("/api/chat")
def chat(request: ChatRequest) -> ChatResponse:
    return ChatResponse(reply=run_agent(request.message))


# The model couldn't answer right now. Trying again later usually works.
@app.exception_handler(ModelBusyError)
def model_busy(request: Request, error: ModelBusyError) -> JSONResponse:
    message = "The model is busy right now. Please try again in a minute."
    return JSONResponse(status_code=503, content={"error": message})


# Any error we didn't expect ends up here. The details go to the terminal.
@app.exception_handler(Exception)
def unexpected_error(request: Request, error: Exception) -> JSONResponse:
    message = "Something went wrong. Look in the server terminal."
    return JSONResponse(status_code=500, content={"error": message})
