"""SG-036 UI integration tests (real app, no browser, no mocks)."""

from __future__ import annotations

from fastapi.testclient import TestClient

from scholargraph.api.app import app

client = TestClient(app, raise_server_exceptions=False)


def test_index_serves_template_without_initializing_models(monkeypatch) -> None:
    def unexpected_model_load():
        raise AssertionError("Landing page initialized the search service")
    monkeypatch.setattr("scholargraph.api.app.get_service", unexpected_model_load)
    r = client.get("/")
    assert r.status_code == 200
    assert "ScholarGraph VN" in r.text
    assert "/static/app.js" in r.text
    assert "https://" not in r.text  # offline: no CDN


def test_index_reports_missing_snapshot(monkeypatch, tmp_path) -> None:
    monkeypatch.setattr("scholargraph.api.app.PROJECT_ROOT", tmp_path)
    response = client.get("/")
    assert response.status_code == 500
    assert "Snapshot manifest unavailable" in response.json()["detail"]


def test_static_js_no_cdn() -> None:
    r = client.get("/static/app.js")
    assert r.status_code == 200
    assert "fetch" in r.text
    assert "https://" not in r.text


def test_search_to_detail_flow() -> None:
    s = client.get("/search", params={"q": "cancer therapy", "method": "hybrid", "top_k": 3})
    assert s.status_code == 200 and len(s.json()["results"]) == 3
    assert s.json()["results"][0]["snippet"]
    doc = s.json()["results"][0]["doc_id"]
    assert client.get(f"/paper/{doc}").status_code == 200
    rel = client.get(f"/recommend/{doc}", params={"top_k": 3})
    assert rel.status_code == 200 and len(rel.json()["results"]) == 3


def test_error_states() -> None:
    assert client.get("/search", params={"q": "   ", "method": "bm25"}).status_code in (400, 422)
    assert client.get("/search", params={"q": "diabetes", "top_k": 500}).status_code == 400
    assert client.get("/search", params={"q": "diabetes", "top_k": 0}).status_code in (400, 422)


def test_no_results_and_unknown_doc() -> None:
    r = client.get("/search", params={"q": "zxqvkjwx", "method": "bm25", "top_k": 5})
    assert r.status_code == 200 and r.json()["results"] == []
    assert client.get("/paper/beir:scifact:0").status_code == 404
    assert client.get("/recommend/beir:scifact:0").status_code == 404


def test_title_filter_respects_limit_and_validates_request() -> None:
    params = {"q": "diabetes", "title_must_contain": "diabet", "top_k": 2}
    response = client.get("/search", params=params)
    assert response.status_code == 200
    rows = response.json()["results"]
    assert len(rows) == 2
    assert all("diabet" in row["title"].casefold() for row in rows)
    for limit in (0, -1, 101):
        assert client.get("/search", params={**params, "top_k": limit}).status_code == 400


def test_static_assets_and_health() -> None:
    assert client.get("/static/style.css").status_code == 200
    assert client.get("/health").status_code == 200
