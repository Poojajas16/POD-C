import pytest
from unittest.mock import MagicMock
from app.integrations.whatsapp_client import send_template

def test_send_template_success(mocker):
    # Mock random.choice so it always succeeds
    mocker.patch("app.integrations.whatsapp_client.random.choice", return_value=True)

    # Mock requests.post so it doesn’t hit real API
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"messages": [{"id": "wamid.HBgMNTU5"}]}
    mocker.patch("app.integrations.whatsapp_client.requests.post", return_value=mock_response)

    result = send_template("919444285541", "hello_world")
    assert result["status"] == "sent"
    assert result["to"] == "919444285541"
    assert result["template"] == "hello_world"
