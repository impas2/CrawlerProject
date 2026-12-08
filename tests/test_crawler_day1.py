import asyncio
import unittest
from unittest.mock import patch

from aiohttp import ClientResponseError, web
from aiohttp.test_utils import TestServer

from src.async_crawler import AsyncCrawler


class CrawlerDay1Tests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.active_requests = 0
        self.peak_requests = 0
        app = web.Application()
        app.router.add_get("/pages/{name}", self.delayed_page)
        app.router.add_get("/empty", self.empty_page)
        app.router.add_get("/timeout", self.stalled_page)
        self.server = TestServer(app)
        self.addAsyncCleanup(self.server.close)
        await self.server.start_server()
        self.crawler = AsyncCrawler(max_concurrent=2)
        self.addAsyncCleanup(self.crawler.close)

    def url(self, path: str) -> str:
        return str(self.server.make_url(path))

    async def delayed_page(self, request: web.Request) -> web.StreamResponse:
        self.active_requests += 1
        self.peak_requests = max(self.peak_requests, self.active_requests)
        try:
            response = web.StreamResponse()
            await response.prepare(request)
            await asyncio.sleep(0.05)
            await response.write_eof(request.match_info["name"].encode())
            return response
        finally:
            self.active_requests -= 1

    async def empty_page(self, request: web.Request) -> web.Response:
        return web.Response(text="")

    async def stalled_page(self, request: web.Request) -> web.StreamResponse:
        response = web.StreamResponse()
        await response.prepare(request)
        await asyncio.sleep(1.3)
        return response

    async def test_fetch_url_reuses_and_closes_session(self):
        self.assertEqual(await self.crawler.fetch_url(self.url("/pages/first")), "first")
        session = self.crawler.aiohttp_session
        self.assertEqual(await self.crawler.fetch_url(self.url("/pages/second")), "second")
        self.assertIs(self.crawler.aiohttp_session, session)

        await self.crawler.close()
        self.assertTrue(session.closed)

    async def test_close_before_first_request(self):
        await self.crawler.close()
        self.assertIsNone(self.crawler.aiohttp_session)

    async def test_fetch_url_logs_and_raises_http_error(self):
        url = self.url("/missing")
        with self.assertLogs(level="INFO") as logs:
            with self.assertRaises(ClientResponseError) as raised:
                await self.crawler.fetch_url(url)
        self.assertEqual(raised.exception.status, 404)
        record = "\n".join(logs.output)
        self.assertIn(url, record)
        self.assertIn("404", record)
        self.assertIn("ClientResponseError", record)

    async def test_fetch_url_times_out_before_reading_the_body(self):
        url = self.url("/timeout")
        with self.assertLogs(level="INFO") as logs:
            with self.assertRaises(asyncio.TimeoutError):
                await self.crawler.fetch_url(url)
        record = "\n".join(logs.output)
        self.assertIn(f"Timeout fetching URL: {url}", record)
        self.assertNotIn(f"Fetched URL: {url}", record)

    async def test_fetch_urls_keeps_successes_and_empty_body(self):
        page = self.url("/pages/result")
        empty_page = self.url("/empty")
        results = await self.crawler.fetch_urls([page, self.url("/missing"), empty_page])
        self.assertEqual(results, {page: "result", empty_page: ""})

    async def test_fetch_urls_propagates_unexpected_errors(self):
        with patch.object(self.crawler, "fetch_url", side_effect=RuntimeError("boom")):
            with self.assertRaisesRegex(RuntimeError, "boom"):
                await self.crawler.fetch_urls([self.url("/pages/result")])

    async def test_fetch_urls_holds_slots_until_bodies_are_read(self):
        pages = [str(number) for number in range(5)]
        urls = [self.url(f"/pages/{page}") for page in pages]
        results = await self.crawler.fetch_urls(urls)
        self.assertEqual(results, dict(zip(urls, pages)))
        self.assertEqual(self.peak_requests, 2)
