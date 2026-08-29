# Báo cáo MCP Research Paper Agent

## 1. Mô tả

Ứng dụng dùng Google ADK + Gemini làm agent client thay cho Claude Code. Agent kết nối MCP server bằng Streamable HTTP và Bearer token, tự chọn tool, rồi lấy dữ liệu bài báo từ arXiv.

```text
User -> Google ADK/Gemini -> MCP Streamable HTTP + Bearer
     -> Research Paper MCP Server -> arXiv API -> kết quả
```

Các chức năng: `search_papers`, `search_papers_advanced`, `get_paper_details`, `health_check` và resource `server://info`.

## 2. Checklist theo Rubric

Các mục ghi “Claude Code” trong Rubric được kiểm tra bằng Google ADK + Gemini.

### Bài Dễ

| Yêu cầu | Kết quả | Bằng chứng |
|---|---|---|
| MCP Server khởi động được | Đạt | `evidence/server-running.png` |
| Có ít nhất 1-2 tool tự xây | Đạt | Có 4 tool trong `mcp-server/papers.py` |
| Tool giải quyết công việc thực tế | Đạt | Tìm và đọc bài báo trên arXiv |
| Dữ liệu không hard-code | Đạt | Dữ liệu lấy từ arXiv API |
| Agent nhận ra server và tools | Đạt | ADK hiển thị và gọi `search_papers` |
| Agent gọi tool, nhận arguments và dữ liệu | Đạt | `evidence/adk-search-success.png`, `mcp-search-papers.json` |

### Bài Trung bình

| Yêu cầu | Kết quả | Bằng chứng |
|---|---|---|
| Server chạy Streamable HTTP | Đạt | `evidence/server-running.png` |
| Client kết nối qua HTTP | Đạt | `evidence/adk-search-success.png` |
| Authentication được bật | Đạt | Bearer middleware trong `papers.py` |
| Token hợp lệ gọi được tool | Đạt | `mcp-initialize.json`, `mcp-search-papers.json` và ảnh ADK |
| Thiếu token bị từ chối | Đạt | `evidence/auth-missing.json` trả `401` |
| Token sai bị từ chối | Đạt | `evidence/auth-invalid.json` trả `401` |

`auth-valid.txt` trả `400 Missing session ID` thay vì `401`, chứng minh token đã qua authentication; curl chưa thực hiện MCP `initialize`.

### Bài Khó

| Yêu cầu | Kết quả | Bằng chứng |
|---|---|---|
| Có capability/tool mới | Đạt | `mcp-advanced-search.json`, `mcp-paper-details.json` |
| Client cũ vẫn chạy | Đạt | `search_papers` vẫn được ADK gọi thành công |
| Client dùng capability mới | Đạt | MCP client gọi hai tool mới thành công |
| Có resource `server://info` | Đạt | `evidence/mcp-server-info.json` |
| Resource chứa metadata/version | Đạt | Evidence có version `2.0.0` và capability |
| Client đọc metadata trước khi chọn tool | Đạt | ADK preload `server://info`; `mcp-metadata-before-tools.json` ghi thứ tự đọc metadata trước `list_tools` |

