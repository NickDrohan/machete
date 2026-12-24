"""Bound each blocking UCI query on Unix and Windows."""
from contextlib import contextmanager
import signal
import threading


def _expired(*_):
    raise TimeoutError("UCI reply timeout")


@contextmanager
def watchdog(proc, seconds):
    if hasattr(signal, "SIGALRM") and threading.current_thread() is threading.main_thread():
        previous = signal.signal(signal.SIGALRM, _expired)
        signal.alarm(seconds)
        try:
            yield
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)
        return

    # Windows pipes cannot be polled with select. End only this child on timeout.
    expired = threading.Event()

    def terminate():
        expired.set()
        proc.kill()

    timer = threading.Timer(seconds, terminate)
    timer.start()
    try:
        yield
    finally:
        timer.cancel()
        timer.join()
        if expired.is_set():
            _expired()
