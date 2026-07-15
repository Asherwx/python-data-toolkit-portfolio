from pathlib import Path
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from data_toolkit.decoder.service import flatten_json_text, format_json, transform_text
from data_toolkit.dynamic_scraper.export import records_to_csv
from data_toolkit.dynamic_scraper.service import collect_dynamic_items
from data_toolkit.errors import ValidationError
from data_toolkit.static_scraper.export import records_to_xlsx
from data_toolkit.static_scraper.parser import parse_quotes
from data_toolkit.static_scraper.service import collect_quotes


router = APIRouter()
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


class DecodeRequest(BaseModel):
    operation: str
    value: str = Field(min_length=1, max_length=1_000_000)


class StaticRequest(BaseModel):
    url: str
    pages: int = Field(default=1, ge=1, le=100)


class DynamicRequest(BaseModel):
    max_clicks: int = Field(default=1, ge=0, le=10)


TOOLS = {
    "static": {
        "number": "01",
        "title_cn": "公开列表采集",
        "title_en": "Static List Scraper",
        "description": "采集专用练习页面，演示分页、去重并导出 Excel。",
    },
    "dynamic": {
        "number": "02",
        "title_cn": "动态网页采集",
        "title_en": "Dynamic Page Scraper",
        "description": "运行本地 JavaScript 演示页，通过 Playwright 导出 CSV。",
    },
    "decoder": {
        "number": "03",
        "title_cn": "数据解码工具",
        "title_en": "Data Decoder",
        "description": "处理 Base64、URL、Unicode 以及嵌套 JSON。",
    },
}


@router.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"tools": TOOLS},
    )


@router.get("/tools/{tool_name}", response_class=HTMLResponse)
async def tool_page(request: Request, tool_name: str) -> HTMLResponse:
    if tool_name not in TOOLS:
        raise ValidationError("Unknown tool")
    return templates.TemplateResponse(
        request=request,
        name="tool.html",
        context={"tool_name": tool_name, "tool": TOOLS[tool_name]},
    )


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/api/decode")
async def decode_api(payload: DecodeRequest) -> dict[str, str]:
    if payload.operation == "json-format":
        result = format_json(payload.value)
    elif payload.operation == "json-flatten":
        result = flatten_json_text(payload.value)
    else:
        result = transform_text(payload.operation, payload.value)
    return {"result": result}


@router.post("/api/static")
async def static_api(request: Request, payload: StaticRequest) -> Response:
    if payload.url == "demo://static":
        sample_dir = Path(__file__).parents[3] / "sample_data"
        unique = {}
        for page in range(1, min(payload.pages, 2) + 1):
            html = (sample_dir / f"static-page-{page}.html").read_text(encoding="utf-8")
            for record in parse_quotes(html, f"bundled://static-page-{page}"):
                unique.setdefault((record.text, record.author), record)
        return Response(
            records_to_xlsx(list(unique.values())),
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": 'attachment; filename="static-records.xlsx"'},
        )

    parsed = urlparse(payload.url)
    if parsed.scheme not in {"http", "https"} or parsed.hostname != "quotes.toscrape.com":
        raise ValidationError("Only the documented practice target is allowed")
    settings = request.app.state.settings
    async with httpx.AsyncClient(headers={"User-Agent": "DataToolkitPortfolio/0.1"}) as client:
        records = await collect_quotes(
            payload.url,
            min(payload.pages, settings.max_pages),
            client,
            ("quotes.toscrape.com",),
        )
    return Response(
        records_to_xlsx(records),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": 'attachment; filename="static-records.xlsx"'},
    )


@router.post("/api/dynamic")
async def dynamic_api(request: Request, payload: DynamicRequest) -> Response:
    host = request.url.hostname or "localhost"
    demo_url = str(request.base_url).rstrip("/") + "/demo/dynamic.html"
    records = await collect_dynamic_items(
        demo_url,
        (host,),
        payload.max_clicks,
        request.app.state.settings.output_dir,
    )
    return Response(
        records_to_csv(records),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="dynamic-records.csv"'},
    )
