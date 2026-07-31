import logging
from pathlib import Path


# Project root:
# agentic-spreadsheet-agent/
PROJECT_ROOT = Path(__file__).resolve().parent.parent

LOG_DIR = PROJECT_ROOT / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOG_FILE = LOG_DIR / "agent.log"


logger = logging.getLogger("SpreadsheetAgent")
logger.setLevel(logging.INFO)
logger.propagate = False


# Duplicate handlers se bachne ke liye
if not logger.handlers:
    file_handler = logging.FileHandler(
        LOG_FILE,
        encoding="utf-8",
    )

    console_handler = logging.StreamHandler()

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)


logger.info("Logger initialized. Log file: %s", LOG_FILE)