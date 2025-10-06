from loguru import logger as _logger
from pathlib import Path
from core.config import AppConfig

# Configure logger on import
_config = AppConfig.load()
logs_dir = Path(_config.paths.logs_dir)
logs_dir.mkdir(parents=True, exist_ok=True)

# Remove default handler to control formatting
_logger.remove()

# Console handler
_logger.add(lambda msg: print(msg, end=""), level="INFO", format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | {message}\n")

# File rotation
_logger.add(str(logs_dir / "yui.log"), rotation="5 MB", retention="10 days", level="DEBUG", format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}")

logger = _logger
