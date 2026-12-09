import logging

from backend.database.connection import init_db
from backend.database.log_repository import get_recent_logs, save_log
from backend.database.repository import get_or_create_application


class DatabaseLogHandler(logging.Handler):
    """A Python logging handler that saves every log message in the database."""

    def __init__(self, application_name: str = "Local Computer", is_simulated: bool = False):
        super().__init__()
        self.application_id = get_or_create_application(application_name)
        self.is_simulated = is_simulated

    def emit(self, record: logging.LogRecord) -> None:
        try:
            if record.levelno >= logging.ERROR:
                level = "ERROR"
            elif record.levelno >= logging.WARNING:
                level = "WARNING"
            else:
                level = "INFO"
            save_log(
                service_name=record.name,
                level=level,
                message=record.getMessage(),
                application_id=self.application_id,
                is_simulated=self.is_simulated,
            )
        except Exception:
            self.handleError(record)


def get_logger(service_name: str, is_simulated: bool = False) -> logging.Logger:
    """Return a logger whose messages are saved in the database."""
    init_db()
    logger = logging.getLogger(service_name)
    logger.setLevel(logging.INFO)
    if not any(isinstance(handler, DatabaseLogHandler) for handler in logger.handlers):
        logger.addHandler(DatabaseLogHandler(is_simulated=is_simulated))
    return logger


if __name__ == "__main__":
    logger = get_logger("demo_app", is_simulated=True)
    logger.info("Customer logged in")
    logger.warning("Database query took 1800 ms")
    logger.error("Database connection failed")
    print("Saved 3 logs. Latest logs in the database:")
    for row in get_recent_logs(3):
        print(row)