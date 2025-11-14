from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from graph_service import run_agent
import uvicorn

app = FastAPI(title="Vietnamese Stock Market Agent", version="2.0.0")

class QueryRequest(BaseModel):
    question: str


class QueryResponse(BaseModel):
    answer: str

@app.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """
    Endpoint xử lý câu hỏi của người dùng
    """
    try:
        answer = run_agent(request.question)
        return QueryResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Lỗi xử lý: {str(e)}")


@app.get("/")
async def root():
    return {
        "message": "Vietnamese Stock Market Agent",
        "version": "2.0.0",
        "architecture": "LangGraph",
        "features": [
            "Tra cứu thông tin công ty",
            "Dữ liệu giá lịch sử",
            "Tính SMA (Simple Moving Average)",
            "Tính RSI (Relative Strength Index)"
        ],
        "endpoints": {
            "POST /query": "Gửi câu hỏi về chứng khoán Việt Nam"
        }
    }


if __name__ == "__main__":
    print("Docs: http://127.0.0.1:8000/docs")
    uvicorn.run(app, host="0.0.0.0", port=8000)