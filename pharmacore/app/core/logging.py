"""Simple internal logging layer for Pharmacore system visibility."""

import logging
import json
from datetime import datetime

# Configure basic logging to console
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)

logger = logging.getLogger("pharmacore")

def log_event(event_type: str, metadata: dict = None):
    """Log a structured event for internal visibility (cache, interaction, search)."""
    payload = {
        "event": event_type,
        "timestamp": datetime.utcnow().isoformat(),
        "data": metadata or {}
    }
    # In a real system, this might go to a file or an external service.
    # For now, we'll use standard logging for console visibility.
    logger.info(f"EVENT:{event_type} | {json.dumps(payload['data'])}")

def log_cache(hit: bool, key: str):
    """Specific helper for cache visibility."""
    log_event("cache_hit" if hit else "cache_miss", {"key": key})

def log_interaction(drug_names: list):
    """Specific helper for interaction check visibility."""
    log_event("interaction_checked", {"drugs": drug_names})
