from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from data_toolkit.config import Settings
from data_toolkit.errors import DecodeError, ExtractionError, ValidationError

from .routes import router


def create_app(settings: Settings | None = None) -> FastAPI:
    app = FastAPI(
        title="Python Data Toolkit Portfolio",
        description="Safe, reproducible data extraction and decoding demos.",
    )
    app.state.settings = settings or Settings()

    web_dir = Path(__file__).parent
    project_dir = Path(__file__).parents[3]
    app.mount("/static", StaticFiles(directory=web_dir / "static"), name="static")
    app.mount("/demo", StaticFiles(directory=project_dir / "sample_data"), name="demo")
    app.include_router(router)

    @app.exception_handler(ValidationError)
    async def validation_error_handler(
        request: Request, exc: ValidationError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"code": "validation_error", "message": str(exc)},
        )

    @app.exception_handler(DecodeError)
    async def decode_error_handler(request: Request, exc: DecodeError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"code": "decode_error", "message": str(exc)},
        )

    @app.exception_handler(ExtractionError)
    async def extraction_error_handler(
        request: Request, exc: ExtractionError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=502,
            content={"code": "extraction_error", "message": str(exc)},
        )

    return app


app = create_app()

