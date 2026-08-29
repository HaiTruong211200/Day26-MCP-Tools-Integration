# Versioning / bài khó

Server công bố resource `server://info` với version `2.0.0` và danh sách capability.

- `search_papers` là v1, giữ nguyên để client cũ tiếp tục hoạt động.
- `search_papers_v2` là v2, thêm lọc `categories` (ví dụ `cs.AI`, `cs.CL`) và tùy chọn
  `include_abstract`.
- Client mới nên đọc `server://info`, ưu tiên v2 khi capability phù hợp, rồi fallback về
  `search_papers` nếu chỉ hỗ trợ v1.
- Không đổi tên hoặc xóa field bắt buộc của v1.
