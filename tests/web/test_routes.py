from pathlib import Path
from io import BytesIO

from fastapi.testclient import TestClient
from openpyxl import load_workbook

from data_toolkit.config import Settings
from data_toolkit.web.app import create_app


def make_client(tmp_path: Path) -> TestClient:
    return TestClient(
        create_app(
            Settings(
                output_dir=tmp_path,
                allowed_hosts=("quotes.toscrape.com", "localhost", "127.0.0.1"),
            )
        )
    )


def test_home_page_has_three_bilingual_project_cards(tmp_path: Path) -> None:
    response = make_client(tmp_path).get("/")
    assert response.status_code == 200
    assert "公开列表采集" in response.text
    assert "Dynamic Page Scraper" in response.text
    assert "数据解码工具" in response.text
    assert response.text.count('class="project-card"') == 3
    assert 'rel="icon" href="data:image/svg+xml,' in response.text


def test_health_endpoint(tmp_path: Path) -> None:
    response = make_client(tmp_path).get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_static_api_rejects_non_allowlisted_url(tmp_path: Path) -> None:
    response = make_client(tmp_path).post(
        "/api/static",
        json={"url": "http://127.0.0.1/admin", "pages": 1},
    )
    assert response.status_code == 422
    assert response.json()["code"] == "validation_error"


def test_static_demo_returns_deduplicated_workbook(tmp_path: Path) -> None:
    response = make_client(tmp_path).post(
        "/api/static",
        json={"url": "demo://static", "pages": 2},
    )
    assert response.status_code == 200
    assert "spreadsheetml" in response.headers["content-type"]
    sheet = load_workbook(BytesIO(response.content)).active
    assert sheet.max_row == 4


def test_decoder_api_returns_structured_result(tmp_path: Path) -> None:
    response = make_client(tmp_path).post(
        "/api/decode",
        json={"operation": "base64-decode", "value": "5L2g5aW9"},
    )
    assert response.status_code == 200
    assert response.json() == {"result": "你好"}


def test_decoder_api_formats_json(tmp_path: Path) -> None:
    response = make_client(tmp_path).post(
        "/api/decode",
        json={"operation": "json-format", "value": '{"message":"你好"}'},
    )
    assert response.status_code == 200
    assert '"message": "你好"' in response.json()["result"]


def test_tool_pages_exist(tmp_path: Path) -> None:
    client = make_client(tmp_path)
    for tool in ("static", "dynamic", "decoder"):
        response = client.get(f"/tools/{tool}")
        assert response.status_code == 200
        assert "tool-shell" in response.text
