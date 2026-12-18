import logging

log = logging.getLogger(__name__)


def bip(vezes: int) -> None:
    try:
        import winsound

        for _ in range(vezes):
            winsound.Beep(880, 250)
    except (ImportError, RuntimeError):
        log.info("Som indisponível neste sistema.")
