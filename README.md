# Vietnamese Stock Market Agent

## Giới thiệu

Dự án này giúp tra cứu và phân tích dữ liệu chứng khoán Việt Nam bằng tiếng Việt.  
Sử dụng Cohere làm mô hình ngôn ngữ, LangGraph để quản lý luồng xử lý, FastAPI làm backend, và thư viện vnstock để lấy dữ liệu thực tế từ các sàn chứng khoán.

## Tính năng

- Tra cứu thông tin công ty theo mã chứng khoán (ví dụ: VNM, HPG, VCB)
- Lấy dữ liệu giá cổ phiếu trong khoảng thời gian nhất định
- Tính toán các chỉ số kỹ thuật cơ bản như SMA
- Trả lời câu hỏi tự nhiên bằng tiếng Việt dựa trên dữ liệu thật

## Cấu trúc thư mục

AITest/
app.py # API chính chạy bằng FastAPI
graph.py # Định nghĩa LangGraph và các nodes
graph_service.py # Dịch vụ xử lý và gọi LangGraph
.env # Chứa COHERE_API_KEY 
requirements.txt # Danh sách thư viện cần cài
## Cài đặt

1. Cài Python 3.10 hoặc mới hơn  
2. Tạo và kích hoạt môi trường ảo:
python -m venv .venv
.venv\Scripts\activate (Windows)
source .venv/bin/activate (Mac/Linux)
3. Cài thư viện cần thiết:
pip install -r requirements.txt
4. Tạo file `.env` và thêm nội dung sau:
COHERE_API_KEY=your_api_key_here
## Chạy dự án

Chạy lệnh sau trong terminal:
python app.py
hoặc:
uvicorn app:app --reload

Mở trình duyệt và truy cập:
http://localhost:8000
## Cách sử dụng API

### 1. Kiểm tra server
- Endpoint: `GET /`
- Trả về thông tin giới thiệu API

### 2. Gửi truy vấn chứng khoán
- Endpoint: `POST /query`
- Ví dụ request:
  ```json
  {
    "question": "Cho biết giá cổ phiếu VNM trong 10 ngày gần nhất"
  }
Ví dụ response:
{
  "answer": "Giá cổ phiếu VNM trung bình trong 10 ngày qua là 72,300 VND"
}