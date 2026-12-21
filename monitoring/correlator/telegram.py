import json
from urllib.request import Request, urlopen


def send_to_telegram(message: str, *, token: str, chat_id: str) -> bool:
    """Deliver one plaintext message; the Correlator owns retry and metrics."""
    request = Request(
        f"https://api.telegram.org/bot{token}/sendMessage",
        data=json.dumps({"chat_id": chat_id, "text": message}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=5) as response:
        result = json.load(response)
    return isinstance(result, dict) and result.get("ok") is True
