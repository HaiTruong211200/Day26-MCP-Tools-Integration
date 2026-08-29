# Streamable HTTP

Server hiện chạy mặc định qua Streamable HTTP:

```powershell
cd src
python server.py
```

Endpoint MCP:

```text
http://127.0.0.1:8085/mcp
```

Có thể đổi cấu hình trong `.env`:

```dotenv
MCP_TRANSPORT=streamable-http
MCP_HOST=127.0.0.1
MCP_PORT=8085
```

Đăng ký với Codex bằng URL:

```powershell
codex mcp remove research-papers
codex mcp add research-papers --url http://127.0.0.1:8085/mcp
```

Sau đó khởi động lại Codex, dùng `/mcp` và thử câu hỏi tự nhiên.

Để quay lại local stdio:

```dotenv
MCP_TRANSPORT=stdio
```

Streamable HTTP hiện chưa bật authentication; bước tiếp theo của rubric trung bình là
thêm Bearer token và kiểm tra token đúng/sai/thiếu.
