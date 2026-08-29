# Bearer token authentication

The Streamable HTTP server now requires a Bearer token.

Set it in `.env`:

```dotenv
MCP_AUTH_TOKEN=replace-with-a-long-random-token
```

Run the server:

```powershell
python server.py
```

Configure Codex with the same token in the current PowerShell session:

```powershell
$env:RESEARCH_MCP_TOKEN = "dev-token-abc123"
codex mcp remove research-papers
codex mcp add research-papers --url http://127.0.0.1:8085/mcp --bearer-token-env-var RESEARCH_MCP_TOKEN
```

The expected behavior is:

- valid token: tools are listed and callable;
- missing token: HTTP 401;
- wrong token: HTTP 401/403, depending on the MCP client/server middleware.

## Đọc `server://info` không qua model

Đặt token rồi chạy MCP client trực tiếp:

```powershell
$env:MCP_AUTH_TOKEN = "dev-token-abc123"
python scripts\read_server_info.py
```

Script tự initialize MCP session, gọi `resources/read` và in JSON version/capability ra terminal.

## Kiểm thử MCP client thật

`test_tools.py` gọi trực tiếp Python functions. Để kiểm tra đúng flow MCP, dùng:

```powershell
$env:MCP_AUTH_TOKEN = "dev-token-abc123"
python scripts\test_mcp_client.py
```

Script này thực hiện `initialize` → `list_tools` → `call_tool(search_papers)` qua HTTP.

Never commit `.env` or a real production token. Replace the development token before
sharing or deploying the server.
