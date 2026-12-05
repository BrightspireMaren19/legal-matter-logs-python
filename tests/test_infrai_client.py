from unittest.mock import Mock, patch

import pytest

from infrai_client import InfraiClient, InfraiError


def test_unsuccessful_429_retries_with_retry_after():
    limited = Mock(status_code=429, headers={"Retry-After": "2"})
    limited.json.return_value = {"ok": False, "error": {"code": "RATE_LIMITED"}}
    success = Mock(status_code=200)
    success.json.return_value = {"ok": True, "data": {"accepted": True}}
    with patch("infrai_client.requests.request", side_effect=[limited, success]) as request, patch("infrai_client.time.sleep") as sleep:
        assert InfraiClient("test").call("POST", "/v1/logs/ingest") == {"accepted": True}
    assert request.call_count == 2
    sleep.assert_called_once_with(2.0)


def test_other_rejections_preserve_error():
    response = Mock(status_code=400)
    response.json.return_value = {"ok": False, "error": {"code": "INVALID_ARGUMENT"}}
    with patch("infrai_client.requests.request", return_value=response), pytest.raises(InfraiError) as caught:
        InfraiClient("test").call("POST", "/v1/logs/ingest")
    assert caught.value.status == 400
    assert caught.value.error["code"] == "INVALID_ARGUMENT"
