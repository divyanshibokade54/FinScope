import os
import logging
from app import app

# Configure logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

# Create cache directory if it doesn't exist
if not os.path.exists("cache"):
    os.makedirs("cache")
    logger.info("Created cache directory")

if __name__ == "__main__":
    logger.info("Starting Financial Futures application")
    app.run(host="0.0.0.0", port=8001, debug=True)
