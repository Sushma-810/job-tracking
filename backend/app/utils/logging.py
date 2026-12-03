import logging


def setup_logging(level: str = "INFO") -> None:
    """Plain-text logs to stdout (works well with Docker/Kubernetes).

    Never log passwords, tokens or database URLs anywhere in the code base.
    """
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        force=True,
    )
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
