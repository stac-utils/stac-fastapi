from datetime import UTC, datetime

import pytest
from starlette.responses import JSONResponse as StarletteJSONResponse

from stac_fastapi.api import models
from stac_fastapi.api.models import GeoJSONResponse, JSONResponse, JSONSchemaResponse

orjson = pytest.importorskip("orjson")

item = {
    "type": "Feature",
    "id": "été-1",
    "geometry": {"type": "Point", "coordinates": [2.35, 48.8566]},
    "bbox": [2.35, 48.8566, 2.35, 48.8566],
    "properties": {"datetime": "2000-01-01T00:00:00Z", "gsd": 0.5, "cloud": None},
    "links": [{"rel": "self", "href": "https://example.com/items/été-1"}],
    "assets": {},
}


@pytest.mark.parametrize(
    "response_class", [JSONResponse, GeoJSONResponse, JSONSchemaResponse]
)
def test_responses_render_like_starlette(response_class):
    assert response_class(item).body == StarletteJSONResponse(item).body


def test_responses_render_with_orjson():
    # Starlette's json.dumps cannot serialize a datetime, orjson can.
    content = {"datetime": datetime(2000, 1, 1, tzinfo=UTC)}

    assert GeoJSONResponse(content).body == b'{"datetime":"2000-01-01T00:00:00+00:00"}'


def test_responses_render_with_json_without_orjson(monkeypatch):
    monkeypatch.setattr(models, "orjson", None)

    assert GeoJSONResponse(item).body == StarletteJSONResponse(item).body
    with pytest.raises(TypeError):
        GeoJSONResponse({"datetime": datetime(2000, 1, 1, tzinfo=UTC)})
