import pytest
from google.genai import errors

from app.services.llm_service import AIServiceError, ai_unavailable_status


def client_error(code):
    return errors.ClientError(code, {"error": {"code": code, "message": "x"}})


def server_error(code):
    return errors.ServerError(code, {"error": {"code": code, "message": "x"}})


def test_quota_error_maps_to_429():
    assert ai_unavailable_status(client_error(429)) == 429


@pytest.mark.parametrize("code", [503, 504])
def test_overload_and_timeout_map_to_503(code):
    assert ai_unavailable_status(server_error(code)) == 503


@pytest.mark.parametrize("code", [400, 401, 403, 404])
def test_other_api_errors_are_not_treated_as_busy(code):
    assert ai_unavailable_status(client_error(code)) is None


def test_non_api_errors_are_not_treated_as_busy():
    assert ai_unavailable_status(AIServiceError("empty response")) is None
    assert ai_unavailable_status(ValueError("bad")) is None
