from fastapi import FastAPI

from slither_speech.routes import runtime


def create_app() -> FastAPI:
    app = FastAPI(
        title="SlitherSpeech",
        summary="FastAPI HTTP adapter for SpeakSwiftlyTool.",
        version="0.1.0",
    )

    app.include_router(runtime.router)

    return app


app = create_app()
