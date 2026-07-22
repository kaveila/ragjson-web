"""Entry point — start the ragjson-web server."""

import uvicorn

from ragjson_web.config import AppConfig
from ragjson_web.app import create_app


def main() -> None:
    config = AppConfig()
    app = create_app(config)
    uvicorn.run(
        app,
        host=config.host,
        port=config.port,
        log_level=config.log_level.lower(),
    )


if __name__ == "__main__":
    main()
