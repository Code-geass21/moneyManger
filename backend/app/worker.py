import logging
import signal
import time
from collections.abc import Callable

from app.config import get_settings
from app.jobs import backup, card_autopay, cleanup, goals, rates, repeats

settings = get_settings()
logging.basicConfig(
    level=getattr(logging, settings.log_level.upper(), logging.INFO),
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("money.worker")

_RUNNING = True


def _handle_signal(signum, _frame):
    global _RUNNING
    logger.info("Worker received signal %s; shutting down gracefully.", signum)
    _RUNNING = False


def safe_run(job_name: str, fn: Callable[[], dict]) -> None:
    try:
        result = fn()
        logger.debug("Job '%s' finished: %s", job_name, result)
    except Exception:
        logger.exception("Job '%s' failed with unhandled error", job_name)


def run_forever(poll_seconds: int = 60) -> None:
    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    jobs = [
        ("repeats", repeats.run),
        ("card_autopay", card_autopay.run),
        ("rates", rates.run),
        ("goals", goals.run),
        ("backup", backup.run),
        ("cleanup", cleanup.run),
    ]

    logger.info("Money Manager worker started (poll=%ss, version=%s)", poll_seconds, settings.app_version)
    while _RUNNING:
        for name, fn in jobs:
            if not _RUNNING:
                break
            safe_run(name, fn)
        for _ in range(poll_seconds):
            if not _RUNNING:
                break
            time.sleep(1)
    logger.info("Money Manager worker stopped.")


if __name__ == "__main__":
    run_forever()
