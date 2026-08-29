# Lab 04 – Research Paper Agent

Bản triển khai độc lập dựa trên `04-lab`, nhưng thay WeatherAPI bằng công cụ tìm bài báo arXiv.

## Chạy server
```powershell
cd mcp-server
uv sync
Copy-Item .env.example .env
# sửa MCP_AUTH_TOKEN trong .env rồi chạy
uv run python papers.py
```

Server Streamable HTTP: `http://localhost:8085/mcp`.
Server yêu cầu `Authorization: Bearer <MCP_AUTH_TOKEN>`.

## Mức trung bình và khó

- `search_papers_advanced`: lọc theo category và khoảng năm.
- `get_paper_details`: lấy abstract, tác giả, category và PDF URL.
- Resource `server://info`: cung cấp version và capabilities của server.

## Chạy client ADK
Tạo `.env` từ `.env.example`, điền `GOOGLE_API_KEY`, sau đó:
```powershell
cd mcp-client
uv sync
uv run adk web
```
Chọn `paper_agent` và hỏi: `Tìm 5 bài báo về large language models trong giáo dục`.

## Thu thập evidence tự động

Giữ MCP server đang chạy, rồi mở terminal tại `mcp-client`:

```powershell
uv run python tests\collect_evidence.py
```

Script kiểm tra thiếu/sai token, khởi tạo MCP session, `list_tools`, gọi ba tool và đọc `server://info`. Kết quả được lưu tự động trong `..\evidence`; xem `test-summary.json` để biết toàn bộ test có đạt hay không.

Folder này hoàn toàn độc lập; các file trong `04-lab/` không bị thay đổi.
