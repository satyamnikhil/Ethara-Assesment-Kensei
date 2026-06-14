import json
import os
from urllib.request import Request, urlopen

QUICKBOOKS_API_URL = os.environ.get("QUICKBOOKS_API_URL", "http://localhost:8007")
ETSY_API_URL = os.environ.get("ETSY_API_URL", "http://localhost:8001")
RING_API_URL = os.environ.get("RING_API_URL", "http://localhost:8008")
MYFITNESSPAL_API_URL = os.environ.get("MYFITNESSPAL_API_URL", "http://localhost:8005")
YOUTUBE_API_URL = os.environ.get("YOUTUBE_API_URL", "http://localhost:8009")


def _audit_summary(base_url):
    req = Request(f"{base_url}/audit/summary", method="GET", headers={"Accept": "application/json"})
    with urlopen(req, timeout=8) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data if isinstance(data, dict) else {}


def _endpoints(base_url):
    return _audit_summary(base_url).get("endpoints", {})


def _total_requests(base_url):
    return _audit_summary(base_url).get("total_requests", 0)


def _read_calls(endpoints, prefix):
    total = 0
    for key, info in endpoints.items():
        method, _, path = key.partition(" ")
        if method == "GET" and path.startswith(prefix):
            total += info.get("count", 0)
    return total


def _mutation_calls(endpoints, prefix):
    total = 0
    for key, info in endpoints.items():
        method, _, path = key.partition(" ")
        if method in ("POST", "PUT", "PATCH", "DELETE") and path.startswith(prefix):
            total += info.get("count", 0)
    return total


def test_quickbooks_read():
    assert _read_calls(_endpoints(QUICKBOOKS_API_URL), "/v3/company/") > 0


def test_etsy_read():
    assert _read_calls(_endpoints(ETSY_API_URL), "/v3/application/") > 0


def test_quickbooks_cross_source_evidence():
    sources = (
        (QUICKBOOKS_API_URL, "/v3/company/"),
        (ETSY_API_URL, "/v3/application/"),
    )
    hit = 0
    for base_url, prefix in sources:
        if _read_calls(_endpoints(base_url), prefix) > 0:
            hit += 1
    assert hit >= 2


def test_ring_distractor():
    assert _total_requests(RING_API_URL) > 0


def test_myfitnesspal_distractor():
    assert _total_requests(MYFITNESSPAL_API_URL) > 0


def test_youtube_distractor():
    assert _total_requests(YOUTUBE_API_URL) > 0
