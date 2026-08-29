# Research Paper Discovery MCP (arXiv)

> Nguồn dữ liệu duy nhất hiện tại là arXiv; OpenAlex không còn được sử dụng.

MCP server tìm bài báo khoa học theo chủ đề bằng dữ liệu thật từ OpenAlex.

## Cấu trúc

```text
research-paper-mcp/
|-- clients/                 # Kết nối nguồn dữ liệu bên ngoài
|   `-- openalex_client.py
|-- tools/                   # Mỗi MCP tool nằm trong một file riêng
|   |-- search_papers.py
|   `-- get_paper_details.py
|-- mcp_server/              # Khởi tạo MCPServer và đăng ký tools
|   `-- app.py
|-- tests/                   # Kiểm thử client và data mapping
|   `-- test_openalex_client.py
|-- scripts/                 # Script gọi tool thủ công
|   `-- test_tools.py
|-- server.py                # Entry point chạy server qua stdio
`-- requirements.txt
```

## Use case

Người dùng thường phải mở nhiều trang, nhập từ khóa, lọc năm xuất bản, kiểm tra open
access và đối chiếu số trích dẫn. Server này cho phép Codex hoặc MCP client thực hiện
các bước đó từ một yêu cầu bằng ngôn ngữ tự nhiên.

## Tools

### `search_papers`

Tìm bài theo chủ đề. Các input:

- `query` (bắt buộc): chủ đề hoặc từ khóa.
- `limit`: 1-50, mặc định 10.
- `from_year`, `to_year`: khoảng năm xuất bản.
- `open_access_only`: chỉ lấy bài open access.
- `sort_by`: `relevance`, `newest` hoặc `citations`.

Output gồm tổng số kết quả và danh sách metadata ngắn: OpenAlex ID, tiêu đề, tác giả,
năm, tạp chí/nguồn, DOI, số trích dẫn, trạng thái open access và landing page.

### `get_paper_details`

Nhận `paper_id` là OpenAlex Work ID hoặc DOI. Output gồm metadata đầy đủ, abstract,
tổ chức của tác giả, topics và URL PDF open-access nếu OpenAlex cung cấp.

## Cài đặt và chạy

Yêu cầu Python 3.10 trở lên.

```powershell
cd research-paper-mcp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python server.py
```

Server sử dụng `stdio`, vì vậy khi chạy trực tiếp nó sẽ chờ MCP client kết nối.
OpenAlex có thể dùng ở mức cơ bản không cần key. Có thể đặt thêm:

```powershell
Copy-Item .env.example .env
# Sau đó sửa OPENALEX_API_KEY và OPENALEX_EMAIL trong .env
```

Server tự động đọc file `.env` khi khởi động. `OPENALEX_API_KEY` là tùy chọn;
`OPENALEX_EMAIL` nên dùng email thật của người vận hành. File `.env` đã được loại khỏi Git.

## Đăng ký với Codex

Chạy từ thư mục gốc của repository và thay đường dẫn bằng đường dẫn tuyệt đối trên máy:

```powershell
codex mcp add research-papers -- "C:\absolute\path\research-paper-mcp\.venv\Scripts\python.exe" "C:\absolute\path\research-paper-mcp\server.py"
codex mcp list
```

Sau khi khởi động lại Codex, dùng `/mcp` để kiểm tra server và thử câu hỏi:

> Tìm 5 bài open access từ năm 2024 về RAG trong giáo dục, ưu tiên bài được trích dẫn nhiều. Sau đó tóm tắt bài đứng đầu.

Codex dự kiến gọi `search_papers`, chọn kết quả phù hợp, gọi `get_paper_details`, rồi
tự tổng hợp câu trả lời từ metadata và abstract.

## Chạy kiểm thử

Các test dùng mock HTTP, không gọi mạng:

```powershell
cd research-paper-mcp
python -m unittest discover -s tests -v
```

### Gọi thử hai tool bằng dữ liệu thật

Không cần mở Codex. Script tìm bài rồi tự lấy chi tiết kết quả đầu tiên:

```powershell
cd research-paper-mcp
.\.venv\Scripts\python.exe scripts\test_tools.py
```

Có thể truyền chủ đề và bộ lọc:

```powershell
.\.venv\Scripts\python.exe scripts\test_tools.py `
  "retrieval augmented generation in education" `
  --limit 5 `
  --from-year 2024 `
  --open-access `
  --sort-by citations
```

## Lưu ý dữ liệu

- Tool không tạo dữ liệu giả khi OpenAlex gặp lỗi.
- Trường OpenAlex không cung cấp được trả về dưới dạng `null` hoặc danh sách rỗng.
- Abstract chỉ là metadata do OpenAlex cung cấp; server không tải toàn bộ nội dung PDF.
