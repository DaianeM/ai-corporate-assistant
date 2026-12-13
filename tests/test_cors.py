import os

from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient
import pytest

from api import DEFAULT_CORS_ORIGIN, app, cors_origins, parse_cors_origins


client = TestClient(app)


def test_missing_cors_origins_use_local_default():
    assert parse_cors_origins(None) == [DEFAULT_CORS_ORIGIN]
    assert parse_cors_origins("") == [DEFAULT_CORS_ORIGIN]
    assert parse_cors_origins("   ") == [DEFAULT_CORS_ORIGIN]
    assert parse_cors_origins(" , ") == [DEFAULT_CORS_ORIGIN]


def test_cors_origins_are_split_and_trimmed():
    origins = parse_cors_origins(
        " http://localhost:5173 , http://127.0.0.1:5173 "
    )

    assert origins == [
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ]


def test_wildcard_origin_is_rejected_with_credentials():
    with pytest.raises(ValueError, match="CORS_ORIGINS"):
        parse_cors_origins("*")

    with pytest.raises(ValueError, match="allow_credentials"):
        parse_cors_origins(" http://localhost:5173, * ")


def test_app_cors_middleware_keeps_credentials_and_configured_origins():
    cors_middleware = next(
        middleware
        for middleware in app.user_middleware
        if middleware.cls is CORSMiddleware
    )

    assert cors_middleware.kwargs["allow_credentials"] is True
    assert cors_middleware.kwargs["allow_methods"] == ["*"]
    assert cors_middleware.kwargs["allow_headers"] == ["*"]
    assert cors_middleware.kwargs["allow_origins"] == cors_origins
    assert cors_origins == parse_cors_origins(os.getenv("CORS_ORIGINS"))
    assert "*" not in cors_origins


def test_configured_origin_receives_credentialed_cors_headers():
    origin = cors_origins[0]

    response = client.get(
        "/health",
        headers={"Origin": origin}
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert response.headers["access-control-allow-credentials"] == "true"

    preflight = client.options(
        "/health",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "Authorization,Content-Type"
        }
    )

    assert preflight.status_code == 200
    assert preflight.headers["access-control-allow-origin"] == origin
    assert preflight.headers["access-control-allow-credentials"] == "true"
    assert "POST" in preflight.headers["access-control-allow-methods"]
    assert "authorization" in preflight.headers[
        "access-control-allow-headers"
    ].lower()


def test_unknown_origin_does_not_receive_cors_allowance():
    response = client.get(
        "/health",
        headers={"Origin": "http://unauthorized.example"}
    )

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
