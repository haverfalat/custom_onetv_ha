"""Constants for the Custom OneTV integration."""

DOMAIN = "custom_onetv"

CONF_HOST = "host"
CONF_PORT = "port"
CONF_BACKEND_URL = "backend_url"

DEFAULT_PORT = 8765
DEFAULT_BACKEND_URL = "http://10.0.0.9:3224"

PLATFORMS = ["media_player", "remote", "select", "switch", "button", "sensor", "text"]
