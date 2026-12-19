DOMAIN = "theater_volume_relay"
CONF_HOST = "host"
CONF_PSK = "psk"
CONF_RECEIVER = "receiver"
CONF_CAP = "cap"

DEFAULT_CAP = 68.0
RECEIVER_SCALE = 80  # AT-300 volume_level 1.0 == 80
BASELINE = 1
MAX_STEPS = 6
STARTUP_SECONDS = 90  # after the receiver turns on, the TV volume can be unreliable
STARTUP_QUIET_POLLS = 10  # about 1 s at the baseline before a press counts then
INTERVAL = 0.1
IDLE_INTERVAL = 1.0
ERROR_INTERVAL = 2.0
SHORT_OUTAGE = 10  # seconds; presses made during a shorter dropout are still relayed
BLOCKED_SOURCES = (None, "", "HDMI eARC")
