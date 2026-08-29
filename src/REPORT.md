# Report - Research Paper Discovery MCP

## Use case

Tìm bài báo open-access trên arXiv theo chủ đề người dùng quan tâm, sau đó lấy thông tin
chi tiết và link PDF.

## Flow đã triển khai

```text
Codex / MCP Client
  -> Streamable HTTP + Bearer token
  -> MCP Server :8085/mcp
  -> initialize
  -> list_tools
  -> call_tool
  -> arXiv API
```

Tools được server công bố:

- `search_papers` (v1)
- `search_papers_v2` (v2, thêm category filter và `include_abstract`)
- `get_paper_details`

Resource được công bố:

- `server://info` - version `2.0.0`, source `arxiv`, trạng thái backward compatibility.

## Checklist yêu cầu và bằng chứng

| # | Yêu cầu | Trạng thái | Bằng chứng |
|---:|---|---|---|
| 1 | Server chạy bằng Streamable HTTP | Đã làm | [`mcp_streamable_http.png`](evidence/mcp_streamable_http.png) |
| 2 | Client kết nối được qua HTTP | Đã làm | [`mcp_streamable_http.png`](evidence/mcp_streamable_http.png) |
| 3 | Authentication đã được bật | Đã làm | [`mcp_streamable_http.png`](evidence/mcp_streamable_http.png) |
| 4 | Token hợp lệ được chấp nhận | Đã làm | [`auth-valid.txt`](evidence/auth-valid.txt) - HTTP 400 Missing session ID chứng minh request đã qua auth middleware |
| 5 | Thiếu token bị từ chối | Đã làm trong log server | [`mcp_streamable_http.png`](evidence/mcp_streamable_http.png) - các request `401 Unauthorized` |
| 6 | Token sai bị từ chối | Đã làm | [`auth-invalid.txt`](evidence/auth-invalid.txt) - `401 Unauthorized` |
| 7 | Client gọi `list_tools` qua MCP | Đã làm | Script [`test_mcp_client.py`](scripts/test_mcp_client.py) và danh sách tools hiển thị |
| 8 | Token hợp lệ gọi được tool | Đang hoàn thiện bằng chứng | Chạy lại `test_mcp_client.py`, cần output `call_tool` với `"ok": true` |
| 9 | Resource versioning `server://info` | Đã làm | [`server_infor.png`](evidence/server_infor.png) |
| 10 | Backward compatibility v1/v2 | Đã làm trong code | `server://info` hiển thị v1, v2 và `backward_compatible: true` |
| 11 | Truy cập từ máy khác trong LAN | Chưa thực hiện | Không thuộc phần đã kiểm thử hiện tại |

## Lệnh tạo bằng chứng MCP client

```powershell
cd src
$env:MCP_AUTH_TOKEN = "dev-token-abc123"
python scripts\test_mcp_client.py > evidence\mcp-client-flow.txt 2>&1
```

Output hợp lệ cần có:

```text
===== list_tools =====
search_papers
search_papers_v2
get_paper_details

===== call_tool(search_papers) =====
"ok": true
```

## Kết luận

Các mục 1-7, 9-10 đã được triển khai/có bằng chứng. Mục 8 cần lưu output gọi tool thành
công vào `evidence/mcp-client-flow.txt`. Mục LAN chưa thực hiện nên không đánh dấu đạt.
