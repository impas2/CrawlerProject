# CrawlerProject

Учебный проект второй недели «Параллельность и асинхронность». Цель первого дня — написать асинхронный HTTP-клиент на `aiohttp`, проверить обработку ошибок и сравнить время последовательной и конкурентной загрузки.

## День 1 — crawler_day1

- [План реализации и критерии проверки](DAY1_PLAN.md)
- [Исходники](src/)
- [Тесты](tests/)

## Что почитать перед началом

1. **Корутины и `await`.** Разберись, когда запускается корутина и зачем нужен `asyncio.run()`. [Python — Coroutines](https://docs.python.org/3/library/asyncio-task.html#coroutines)
2. **Один HTTP-запрос.** Прочитай, как открыть `ClientSession`, выполнить GET, прочитать ответ и закрыть ресурсы. Обрати внимание на переиспользование одной сессии и её пула соединений. [aiohttp — Client Quickstart](https://docs.aiohttp.org/en/stable/client_quickstart.html)
3. **Несколько запросов.** Посмотри, как `gather` собирает результаты и что происходит при исключении. Затем разберись, как семафор ограничивает число активных запросов. [Python — asyncio.gather](https://docs.python.org/3/library/asyncio-task.html#asyncio.gather), [Python — asyncio.Semaphore](https://docs.python.org/3/library/asyncio-sync.html#asyncio.Semaphore)

По ходу реализации пригодятся разделы о таймаутах, HTTP-ошибках и локальном тестовом сервере. [aiohttp — Timeouts](https://docs.aiohttp.org/en/stable/client_quickstart.html#timeouts), [aiohttp — Client exceptions](https://docs.aiohttp.org/en/stable/client_reference.html#client-exceptions), [aiohttp — Testing](https://docs.aiohttp.org/en/stable/testing.html)

## Подготовка окружения

Из корня репозитория в терминале macOS или Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

`aiofiles` входит в зависимости по заданию. На первом дне достаточно возвращать страницы строками.
