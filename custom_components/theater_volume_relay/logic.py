"""What one poll of the TV volume means."""


def notches(volume: int, baseline: int, max_steps: int) -> int:
    """Signed receiver steps for this reading; 0 also for jumps too big to be a remote.

    A large jump is drift (TV power-on, or the TV reporting the receiver's level),
    so it is reset without being relayed.
    """
    delta = volume - baseline
    return delta if abs(delta) <= max_steps else 0
