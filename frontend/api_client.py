
import requests
from config.settings import settings


def submit_query(user_query: str) -> dict:
    """Send a resource-management query to the secured FastAPI backend."""

    url = f"{settings.API_BASE_URL.rstrip('/')}/api/v1/query"

    headers = {
        "X-API-Key": settings.RMG_API_KEY.get_secret_value(),
        "Content-Type": "application/json",
    }

    payload = {"user_query": user_query}

    try:
        response = requests.post(
            url,
            json=payload,
            headers=headers,
            timeout=(5, 120),
        )

        response.raise_for_status()
        return response.json()

    except requests.exceptions.Timeout:
        raise RuntimeError(
            "The backend took too long to respond. Please try again."
        ) from None

    except requests.exceptions.ConnectionError:
        raise RuntimeError(
            "Cannot connect to the backend. Make sure FastAPI is running."
        ) from None

    except requests.exceptions.HTTPError as exc:
        status_code = exc.response.status_code

        if status_code == 401:
            message = "Backend authentication failed."
        elif status_code == 422:
            message = "The submitted query is invalid."
        elif status_code == 429:
            message = "Too many requests. Please wait before trying again."
        else:
            message = "The backend could not process your request."

        raise RuntimeError(message) from None
