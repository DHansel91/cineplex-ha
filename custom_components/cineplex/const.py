"""Constants for the Cineplex integration."""

from __future__ import annotations

DOMAIN = "cineplex"
BASE_URL = "https://www.cineplex.de"
TICKET_URL = "https://tickets.cineplex.de/checkout"

CONF_CITY_SLUG = "city_slug"
CONF_CITY_NAME = "city_name"
CONF_CINEMA_ID = "cinema_id"
CONF_CINEMA_NAME = "cinema_name"
CONF_SCAN_INTERVAL = "scan_interval"
CONF_DAYS_AHEAD = "days_ahead"

DEFAULT_SCAN_INTERVAL = 60  # minutes
MIN_SCAN_INTERVAL = 30
MAX_SCAN_INTERVAL = 1440
DEFAULT_DAYS_AHEAD = 0  # 0 = everything Cineplex publishes
MAX_DAYS_AHEAD = 365

# Pseudo cinema id: all cinemas of a city in one entry.
ALL_CINEMAS = "all"
