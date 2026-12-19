"""What one poll of the TV volume means."""


def notches(volume: int, baseline: int, max_steps: int) -> int:
    """Signed receiver steps for this reading; 0 also for jumps too big to be a remote.

    A large jump is drift (TV power-on, or the TV reporting the receiver's level),
    so it is reset without being relayed.
    """
    delta = volume - baseline
    return delta if abs(delta) <= max_steps else 0


def trusted(on_seconds: float, quiet: int, startup_seconds: float, quiet_polls: int) -> bool:
    """Whether a reading off the baseline may be relayed.

    Just after power-on the TV can keep reporting a volume below the baseline, which
    would step the receiver down once per poll. In that window a press only counts
    after the TV has stayed at the baseline for a while.
    """
    return on_seconds >= startup_seconds or quiet >= quiet_polls
