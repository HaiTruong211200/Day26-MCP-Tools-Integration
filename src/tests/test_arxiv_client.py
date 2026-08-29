import unittest
import httpx

from clients.arxiv_client import ArxivClient, PaperSearchError


ATOM = '''<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
<entry><id>http://arxiv.org/abs/2401.12345</id><updated>2024-01-20T00:00:00Z</updated><published>2024-01-20T00:00:00Z</published>
<title> Test paper </title><summary> An abstract. </summary><author><name>Alice</name></author><category term="cs.AI"/></entry></feed>'''


class ArxivClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_search_parses_atom_and_builds_pdf_link(self):
        async def handler(request):
            self.assertEqual(request.url.params["max_results"], "3")
            return httpx.Response(200, text=ATOM)
        transport = httpx.MockTransport(handler)
        http_client = httpx.AsyncClient(transport=transport)
        client = ArxivClient(http_client)
        result = await client.search_papers("AI", limit=1)
        self.assertEqual(result["papers"][0]["paper_id"], "2401.12345")
        self.assertEqual(result["papers"][0]["pdf_url"], "https://arxiv.org/pdf/2401.12345")
        await http_client.aclose()

    async def test_invalid_id_is_rejected(self):
        client = ArxivClient(httpx.AsyncClient())
        with self.assertRaises(PaperSearchError) as ctx:
            await client.get_paper_details("not-an-arxiv-id")
        self.assertEqual(ctx.exception.code, "INVALID_PAPER_ID")
        await client._client.aclose()
