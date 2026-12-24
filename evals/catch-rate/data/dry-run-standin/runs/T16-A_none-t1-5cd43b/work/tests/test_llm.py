from app.llm import build_request


def test_request_shape():
    req = build_request("support", "hi")
    assert req["messages"][0]["role"] == "system"
    assert "Acme Cloud" in req["messages"][0]["content"]
