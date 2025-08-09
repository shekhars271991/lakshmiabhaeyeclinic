import logging
import logging.handlers
import os
from datetime import datetime

def setup_logging():
    """Setup logging configuration with file rotation"""
    
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Create log filename with timestamp
    log_filename = os.path.join(log_dir, "lakshmi_abha_emr.log")
    
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            # Console handler
            logging.StreamHandler(),
            # File handler with rotation
            logging.handlers.RotatingFileHandler(
                log_filename,
                maxBytes=10*1024*1024,  # 10MB
                backupCount=5,
                encoding='utf-8'
            )
        ]
    )
    
    # Get logger
    logger = logging.getLogger("lakshmi_abha_emr")
    logger.info("="*80)
    logger.info(f"Application started at {datetime.now()}")
    logger.info("="*80)
    
    return logger 