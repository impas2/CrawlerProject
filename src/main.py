import asyncio
import logging
from time import perf_counter

from aiohttp import web
from aiohttp.test_utils import TestServer

from async_crawler import AsyncCrawler


async def delayed_page(request: web.Request) -> web.Response:
    await asyncio.sleep(0.3)
    return web.Response(text=request.match_info["page"])


async def main():
    logging.basicConfig(level=logging.INFO)
    app = web.Application()
    app.router.add_get("/pages/{page}", delayed_page)
    durations: dict[int, float] = {}

    async with TestServer(app) as server:
        urls = [str(server.make_url(f"/pages/{number}")) for number in range(1, 6)]
        for limit in (1, 5):
            crawler = AsyncCrawler(max_concurrent=limit)
            try:
                started = perf_counter()
                results = await crawler.fetch_urls(urls)
                elapsed = perf_counter() - started
            finally:
                await crawler.close()

            print(f"Лимит {limit}: {len(results)}/{len(urls)} URL за {elapsed:.3f} с")
            if len(results) == len(urls):
                durations[limit] = elapsed

    if len(durations) == 2:
        print(f"Ускорение: {durations[1] / durations[5]:.2f}×")
    else:
        print("Для сравнения нужны все пять ответов в обоих прогонах.")


if __name__ == "__main__":
    asyncio.run(main())
