import asyncio
from logging import log, INFO

import aiohttp
from aiohttp import ClientResponseError


class AsyncCrawler:

    def __init__(self, max_concurrent: int = 10):
        self.aiohttp_session = None
        self.max_concurrent = max_concurrent if max_concurrent > 0 else 10
        self.semaphore = asyncio.Semaphore(self.max_concurrent)

    async def fetch_url(self, url: str) -> str:
        try:
            if not self.aiohttp_session:
                timeout = aiohttp.ClientTimeout(total=60, connect=3, sock_read=1)
                self.aiohttp_session = aiohttp.ClientSession(timeout=timeout)
            async with self.semaphore:
                log(INFO, f"Fetching URL: {url}")
                async with self.aiohttp_session.get(url=url) as response:
                    response.raise_for_status()
                    fetched_html = await response.text()
                    log(INFO, f"Fetched URL: {url} with status code: {response.status}")
                    return fetched_html

        except ClientResponseError as e:
            log(INFO, f"Error fetching URL: {url} with status code: {e.status} and type: {type(e).__name__}")
            raise
        except asyncio.TimeoutError as e:
            log(INFO, f"Timeout fetching URL: {url} with exception: {e} and type: {type(e).__name__}")
            raise
        except aiohttp.ClientError as e:
            log(INFO, f"Error fetching URL: {url} with exception: {e} and type: {type(e).__name__}")
            raise

    async def fetch_urls(self, urls: list[str]) -> dict[str, str]:
        responses = await asyncio.gather(*[self.fetch_url(url) for url in urls], return_exceptions=True)
        results = dict[str,str]()
        for url, response in zip(urls, responses):
            if isinstance(response, str):
                results[url] = response
            elif isinstance(response, aiohttp.ClientError) or isinstance(response, asyncio.TimeoutError):
                continue
            else:
                raise response
        return results


    async def close(self):
        await self.aiohttp_session.close() if self.aiohttp_session else None
