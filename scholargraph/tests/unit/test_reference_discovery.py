import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from scholargraph.api.app import app
from scholargraph.public_search.openalex import OpenAlexSchemaError
from scholargraph.public_search.references import InvalidReferenceRequest, WorkNotFound, reference_page
from scholargraph.public_search.transport import TransportResponse

ROOT = Path(__file__).resolve().parents[2]


def work(num, **fields):
    return {"id": f"https://openalex.org/W{num}", "title": f"Fixture {num}", **fields}


class FixtureTransport:
    def __init__(self, *pages):
        self.pages = list(pages)
        self.requests = []

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def deadline(self):
        return 30

    def wall_clock(self):
        return datetime(2026, 1, 1, tzinfo=timezone.utc)

    def get(self, source, params, *, deadline):
        assert source == "openalex" and deadline == 30
        self.requests.append(params)
        rows = self.pages.pop(0)
        data = json.dumps({"results": rows, "meta": {
            "count": len(rows), "per_page": params["per_page"],
        }}).encode()
        return TransportResponse(data, hashlib.sha256(data).hexdigest(), "application/json", 0.01, 1)


def test_batch_order_duplicates_self_unresolved_and_paging():
    refs = [work(n)["id"] for n in [1, 2, 2, *range(3, 23)]]
    seed = work(1, referenced_works=refs)
    tx = FixtureTransport([seed], [work(3), work(2)])
    page = reference_page("W1", 0, tx)
    assert (page["source_count"], page["unique_targets"], page["next_offset"]) == (23, 21, 20)
    assert len(page["response_sha256"]) == 2 and len(tx.requests) == 2
    assert tx.requests[1]["filter"] == "openalex_id:" + "|".join(f"W{n}" for n in range(2, 22))
    assert [r["id"] for r in page["references"]] == [f"W{n}" for n in range(2, 22)]
    assert page["references"][0]["metadata"]["title"] == "Fixture 2"
    assert page["references"][2]["metadata"] is None
    last = reference_page("W1", 20, FixtureTransport([seed], [work(22)]))
    assert last["next_offset"] is None and last["references"][0]["id"] == "W22"


@pytest.mark.parametrize("row", [work(1), work(1, referenced_works=None), work(2, referenced_works=[]),
                                 work(1, referenced_works=["W2"]), work(1, referenced_works=[], qrels={}),
                                 {"id": work(1)["id"], "abstract_inverted_index": {"x": [0]}, "referenced_works": []}])
def test_invalid_source_fails(row):
    with pytest.raises(OpenAlexSchemaError):
        reference_page("W1", 0, FixtureTransport([row]))


def test_empty_missing_wrong_child_and_invalid_offset():
    seed = work(1, referenced_works=[])
    assert reference_page("W1", 0, FixtureTransport([seed]))["references"] == []
    with pytest.raises(WorkNotFound):
        reference_page("W1", 0, FixtureTransport([]))
    with pytest.raises(InvalidReferenceRequest):
        reference_page("W1", 1, FixtureTransport([seed]))
    with pytest.raises(OpenAlexSchemaError):
        reference_page("W1", 0, FixtureTransport([work(1, referenced_works=[work(2)["id"]])], [work(3)]))


def test_page_api_and_errors(monkeypatch):
    from scholargraph.api import public_routes
    client = TestClient(app)
    assert client.get("/explore").status_code == 200
    assert client.get("/static/explore.js").status_code == 200
    for rows, expected in [([work(1, referenced_works=[])], 200), ([work(1)], 502), ([], 404)]:
        monkeypatch.setattr(public_routes, "Transport", lambda *a, **kw: FixtureTransport(rows))
        res = client.get("/public/references/W1")
        assert res.status_code == expected
    assert client.get("/public/references/bad").status_code == 422


def test_cli_negative_exit_one(tmp_path):
    for args in [["W1", "--config", str(tmp_path / "missing.json")], ["invalid"], ["W1", "--offset", "-1"]]:
        result = subprocess.run([sys.executable, str(ROOT / "scripts/explore_references.py"), *args],
                                cwd=tmp_path, capture_output=True, text=True)
        assert result.returncode == 1
        assert "FAIL:" in result.stderr and not result.stdout
