#!/usr/bin/env python3
"""Перевірка живості сервісу: стукає в /health і каже кодом виходу, чи він живий.

    python3 tools/healthcheck.py http://127.0.0.1:8000
    echo $?   # 0 живий, 1 відповів не 200, 2 не відповів зовсім

Шлях /health скрипт дописує сам, тому першим аргументом іде адреса сервісу.
Таймаут обов'язковий: перевірка, яка висить вічно, гірша за її відсутність.
Тільки стандартна бібліотека, щоб скрипт запускався будь-де без .venv.
"""

import argparse
import sys
import urllib.error
import urllib.request

OK, UNHEALTHY, UNREACHABLE = 0, 1, 2


def check(base_url: str, timeout: float) -> tuple[int, str]:
    url = base_url.rstrip("/") + "/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            status = response.status
    except urllib.error.HTTPError as error:
        status = error.code
    except (urllib.error.URLError, TimeoutError, OSError) as error:
        reason = getattr(error, "reason", error)
        return UNREACHABLE, f"{url} не відповідає: {reason}"
    if status == 200:
        return OK, f"{url} живий: 200"
    return UNHEALTHY, f"{url} відповів {status}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("url", nargs="?", default="http://127.0.0.1:8000", help="адреса сервісу")
    parser.add_argument("--timeout", type=float, default=3.0, help="секунд на відповідь")
    args = parser.parse_args()
    code, message = check(args.url, args.timeout)
    print(message, file=sys.stderr if code else sys.stdout)
    return code


if __name__ == "__main__":
    sys.exit(main())
