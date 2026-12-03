"""One user-requested outgoing OpenAlex hop, with bounded batch hydration."""
from __future__ import annotations

import json
import re
from datetime import timezone

from .openalex import OpenAlexSchemaError, parse_page
from .transport import Transport

PAGE_SIZE = 20
WORK_ID = re.compile(r"W[1-9][0-9]{0,18}")


class WorkNotFound(ValueError):
    pass


class InvalidReferenceRequest(ValueError):
    pass


def reference_page(work_id: str, offset: int, transport: Transport) -> dict:
    if not WORK_ID.fullmatch(work_id) or type(offset) is not int or offset < 0:
        raise InvalidReferenceRequest("Invalid OpenAlex work ID or offset")
    deadline = transport.deadline()
    fetched = transport.wall_clock().astimezone(timezone.utc)

    def fetch(ids, fields):
        response = transport.get("openalex", {
            "filter": "openalex_id:" + "|".join(ids),
            "per_page": len(ids), "select": fields,
        }, deadline=deadline)
        page = parse_page(response.body, retrieved_at=fetched)
        if page.count != len(page.records) or any(r.source_id not in ids for r in page.records):
            raise OpenAlexSchemaError("unexpected works or incomplete batch")
        return response, page.records

    response, seeds = fetch([work_id], "id,title,referenced_works")
    if not seeds:
        raise WorkNotFound(work_id)
    seed = json.loads(response.body)["results"][0]
    refs = seed.get("referenced_works")
    if not isinstance(refs, list):
        raise OpenAlexSchemaError("missing or invalid referenced_works")
    unique = {}
    for ref in refs:
        if not isinstance(ref, str) or not ref.startswith("https://openalex.org/"):
            raise OpenAlexSchemaError("reference URL")
        target = ref.removeprefix("https://openalex.org/")
        if not WORK_ID.fullmatch(target):
            raise OpenAlexSchemaError("reference work ID")
        if target != work_id:
            unique[target] = None
    if offset and offset >= len(unique):
        raise InvalidReferenceRequest("Offset outside reference list")
    ids = list(unique)[offset:offset + PAGE_SIZE]
    records = {}
    hashes = [response.sha256]
    if ids:
        batch, works = fetch(ids, "id,title,doi,publication_year,abstract_inverted_index")
        hashes.append(batch.sha256)
        records = {w.source_id: {"title": w.title, "year": w.publication_year,
                                 "doi": w.doi, "abstract": w.abstract} for w in works}
    return {"source": "openalex", "work_id": work_id, "title": seeds[0].title,
            "retrieved_at": fetched.isoformat(), "response_sha256": hashes,
            "source_count": len(refs), "unique_targets": len(unique), "offset": offset,
            "next_offset": offset + len(ids) if offset + len(ids) < len(unique) else None,
            "references": [{"id": target, "metadata": records.get(target)} for target in ids]}
