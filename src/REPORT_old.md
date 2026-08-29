# Research Paper Discovery MCP - Report

## 1. Tóm tắt

Project xây dựng một MCP server cho phép Codex tìm và tra cứu bài báo open-access trên
arXiv bằng ngôn ngữ tự nhiên. Server dùng Streamable HTTP và Bearer token authentication.

Nguồn dữ liệu duy nhất là arXiv. Server không sử dụng OpenAlex.

## 2. Use case

Người dùng muốn tìm các bài báo theo chủ đề quan tâm, lọc theo năm hoặc category arXiv,
sau đó xem abstract, tác giả, DOI và link PDF.

Ví dụ:

> Tìm 5 bài báo trên arXiv về large language models trong giáo dục.

## 3. Kiến trúc và flow

```text
User
  |
  v
Codex
  |  HTTP + Authorization: Bearer <token>
  v
MCP Server (Streamable HTTP :8085/mcp)
  |
  +--> search_papers / search_papers_v2
  |        |
  |        +--> arXiv Atom API
  |
  +--> get_paper_details
  |        |
  |        +--> arXiv Atom API
  |
  +--> resource server://info
           |
           +--> version/capability metadata
```

Codex và `scripts/test_mcp_client.py` dùng cùng một MCP flow. Script client là bằng chứng
khách quan không phụ thuộc model: `initialize` → `list_tools` → `call_tool`. Codex chỉ thêm
bước model tự chọn tool sau khi nhận danh sách từ `list_tools`.

Flow chi tiết:

1. Server khởi động tại `http://127.0.0.1:8085/mcp`.
2. Client gửi Bearer token.
3. MCP middleware xác minh token.
4. Client initialize MCP session và khám phá tools/resources.
5. Codex chọn `search_papers` hoặc `search_papers_v2`.
6. Tool gọi arXiv API, phân tích Atom XML và trả JSON có cấu trúc.
7. Khi cần chi tiết, Codex gọi `get_paper_details` bằng arXiv ID.
8. Codex tổng hợp câu trả lời cho người dùng.

## 4. MCP tools

### `search_papers` - v1

Giữ nguyên để bảo đảm backward compatibility.

Input chính: `query`, `limit`, `from_year`, `to_year`, `sort_by`.

Output gồm `paper_id`, title, authors, publication date, categories, abstract, DOI,
link abstract và link PDF. Vì arXiv API không trả citation count nên `citation_count` là
`null`.

### `search_papers_v2` - v2

Thêm:

- Lọc theo `categories`, ví dụ `cs.AI`, `cs.CL`.
- `include_abstract`.
- `api_version: "2.0"`.
- `capabilities_used`.

Client cũ vẫn dùng `search_papers` v1.

### `get_paper_details`

Nhận arXiv ID hoặc URL arXiv và trả metadata đầy đủ, abstract và PDF URL.

## 5. Versioning

Resource `server://info` công bố:

```json
{
  "name": "research-paper-discovery",
  "version": "2.0.0",
  "source": "arxiv",
  "backward_compatible": true
}
```

Client mới đọc resource trước khi chọn v2; client cũ vẫn gọi được v1.

## 6. Authentication

Token được cấu hình bằng:

```dotenv
MCP_AUTH_TOKEN=replace-with-a-long-random-token
```

Server chỉ chấp nhận:

```http
Authorization: Bearer <MCP_AUTH_TOKEN>
```

Hành vi kỳ vọng:

| Tình huống | Kết quả |
|---|---|
| Token đúng | Được initialize và gọi tool |
| Không có token | HTTP 401 |
| Token sai | HTTP 401 hoặc 403 |

## 7. Checklist rubric và bằng chứng

| Tiêu chí | Trạng thái code | Bằng chứng cần lưu |
|---|---|---|
| Server chạy Streamable HTTP | Đã có bằng chứng | `evidence/mcp_streamable_http.png` |
| Client kết nối qua HTTP | Đã có bằng chứng request tới `/mcp` | `evidence/mcp_streamable_http.png` |
| Authentication bật | Đã có bằng chứng | `evidence/mcp_streamable_http.png` và response 401 |
| Token hợp lệ gọi được endpoint | Đã xác nhận auth qua HTTP (400 MCP do thiếu session) | `evidence/auth-valid.txt` |
| Thiếu token bị từ chối | Chưa có file riêng | Tạo `auth-missing.txt` với request không header |
| Token sai bị từ chối | Đã có bằng chứng 401 | `evidence/auth-invalid.txt` |
| Truy cập từ máy khác LAN | Chưa thực hiện | Chỉ đánh dấu đạt nếu có ảnh từ máy khác |
| Versioning/resource | Đã có bằng chứng | `evidence/server_infor.png` |
| Backward compatibility | Đã triển khai trong code | `server://info` và v1/v2 trong resource |

### Evidence hiện có

Các file bằng chứng được lưu tại thư mục [`evidence/`](evidence/):

- `mcp_streamable_http.png`: server khởi động bằng Streamable HTTP, các request 401 và request token đúng.
- `auth-invalid.txt`: token không hợp lệ bị trả `HTTP/1.1 401 Unauthorized`.
- `auth-valid.txt`: token được chấp nhận; response `400 Missing session ID` là lỗi MCP protocol do curl chưa initialize session, không phải lỗi auth.
- `server_infor.png`: output trực tiếp của `read_server_info.py`, chứng minh version `2.0.0`, v1/v2 và `backward_compatible: true`.
- `mcp-client-flow.txt`: output của MCP client thật; phải có cả `list_tools` và `call_tool` thành công mới dùng làm bằng chứng end-to-end.

Tại thời điểm viết report, `list_tools` đã xác nhận kết nối và authentication. Nếu
`call_tool` báo `SSE stream ended without a response`, cần restart server rồi chạy lại
script; chưa đánh dấu tiêu chí “token hợp lệ gọi được tool” cho đến khi output có
`"ok": true`.

Không ghi token thật vào ảnh, report hoặc Git.

## 8. Cách tạo bằng chứng

### Server startup

```powershell
cd src
.\.venv\Scripts\python.exe server.py 2>&1 | Tee-Object ..\evidence\server.log
```

Chụp terminal có `Application startup complete` và port `8085`.

### Authentication

```powershell
mkdir evidence -Force
curl.exe -i http://127.0.0.1:8085/mcp *> evidence\auth-missing.txt
curl.exe -i -H "Authorization: Bearer wrong-token" http://127.0.0.1:8085/mcp *> evidence\auth-invalid.txt
curl.exe -i -H "Authorization: Bearer dev-token-abc123" http://127.0.0.1:8085/mcp *> evidence\auth-valid.txt
```

### Đọc resource không qua model

```powershell
$env:MCP_AUTH_TOKEN = "dev-token-abc123"
.\.venv\Scripts\python.exe scripts\read_server_info.py > evidence\server-info.json
```

### Unit tests

```powershell
python -m unittest discover -s tests -v > evidence\unit-tests.txt 2>&1
```

### MCP client thật và Codex

`scripts/test_tools.py` chỉ là smoke test gọi trực tiếp function. Bằng chứng client-MCP
đúng phải dùng `scripts/test_mcp_client.py`, script thực hiện `initialize`, `list_tools`
và `call_tool` qua Streamable HTTP.

```powershell
$env:MCP_AUTH_TOKEN = "dev-token-abc123"
python scripts\test_mcp_client.py > evidence\mcp-client-flow.txt 2>&1
```

### Codex

Trong Codex dùng `/mcp`, chụp server và tools. Sau đó gửi:

> Chỉ sử dụng MCP server `research-papers`, không dùng Web Search. Tìm 5 bài trên arXiv về large language models trong giáo dục.

Chụp phần Codex gọi `search_papers` và response có `"ok": true`, `"source": "arxiv"`.

## 9. Kết luận

Project đã có nền tảng bài khó: Streamable HTTP, Bearer token, resource metadata,
tool v1/v2 và backward compatibility. Để hoàn tất bộ bằng chứng nộp bài, cần lưu ảnh/output
cho token đúng, token thiếu, token sai và chỉ đánh dấu mục LAN nếu thực sự kiểm thử từ máy
khác trong cùng mạng.
