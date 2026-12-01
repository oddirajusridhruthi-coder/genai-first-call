
import time
import logging

from pymongo.errors import (
    AutoReconnect,
    NetworkTimeout,
    ServerSelectionTimeoutError
)

logging.basicConfig(
    filename="monitor.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

RETRY_ERRORS = (
    AutoReconnect,
    NetworkTimeout,
    ServerSelectionTimeoutError
)


def monitored_db_call(operation, function, max_retries=3):
    for attempt in range(1, max_retries + 1):
        start_time = time.perf_counter()

        try:
            result = function()

            latency = (time.perf_counter() - start_time) * 1000

            logging.info(
                "%s successful | latency=%.2f ms | attempt=%d",
                operation, latency, attempt
            )

            return {
                "result": result,
                "latency_ms": round(latency, 2),
                "attempts": attempt
            }

        except RETRY_ERRORS as error:
            latency = (time.perf_counter() - start_time) * 1000

            logging.warning(
                "%s failed | latency=%.2f ms | attempt=%d | error=%s",
                operation, latency, attempt, error
            )

            if attempt == max_retries:
                raise

            time.sleep(attempt)

        except Exception as error:
            logging.error("%s failed: %s", operation, error)
            raise
