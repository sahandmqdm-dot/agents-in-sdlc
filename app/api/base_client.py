import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from typing import Any, Dict, Optional
from app.utils.logger import get_logger

logger = get_logger("api")

class APIClientError(Exception): pass
class APIConnectionError(APIClientError): pass
class APITimeout(APIClientError): pass
class APIAuthError(APIClientError): pass
class APIResponseError(APIClientError): pass

class BaseAPIClient:
    def __init__(
        self,
        base_url: str,
        timeout: int = 10,
        retries: int = 3,
        backoff_factor: float = 0.5,
        headers: Optional[Dict[str, str]] = None,
        raise_for_status: bool = True,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.raise_for_status = raise_for_status

        self.session = requests.Session()
        self.session.trust_env = True

        default_headers = {
            "Accept": "application/json",
            "User-Agent": "TradingSignalApp/0.1"
        }
        if headers:
            default_headers.update(headers)
        self.session.headers.update(default_headers)

        retry_strategy = Retry(
            total=retries,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=frozenset(["GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS"]),
            backoff_factor=backoff_factor,
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        logger.info("BaseAPIClient initialized", extra={"base_url": self.base_url, "timeout": self.timeout})

    def _build_url(self, path: str) -> str:
        return f"{self.base_url}/{path.lstrip('/')}"

    def _handle_response(self, resp: requests.Response) -> Any:
        logger.debug(f"Response received: {resp.status_code} for {resp.url}")
        if resp.status_code in (401, 403):
            logger.warning("Authentication error", extra={"status_code": resp.status_code, "url": resp.url})
            raise APIAuthError(f"Authentication error: {resp.status_code}")

        if self.raise_for_status and 400 <= resp.status_code < 600:
            msg = f"HTTP {resp.status_code} Error: {resp.text}"
            logger.error(msg)
            raise APIResponseError(msg)

        if resp.text:
            try:
                return resp.json()
            except ValueError:
                logger.error("Invalid JSON in response", extra={"text": resp.text[:200]})
                raise APIResponseError("Invalid JSON in response")
        return None

    def get(self, path: str, params: Optional[Dict] = None, headers: Optional[Dict] = None, timeout: Optional[int] = None) -> Any:
        url = self._build_url(path)
        t = timeout or self.timeout
        try:
            logger.debug(f"GET {url} params={params}")
            resp = self.session.get(url, params=params, headers=headers, timeout=t)
            return self._handle_response(resp)
        except requests.exceptions.Timeout as e:
            logger.warning("Request timeout", exc_info=e)
            raise APITimeout("Request timed out") from e
        except requests.exceptions.ConnectionError as e:
            logger.warning("Connection error", exc_info=e)
            raise APIConnectionError("Network problem (DNS/Proxy/No Internet)") from e
        except requests.exceptions.RequestException as e:
            logger.error("Unhandled requests exception", exc_info=e)
            raise APIClientError(str(e)) from e

    def post(self, path: str, data: Optional[Dict] = None, json_data: Optional[Dict] = None, headers: Optional[Dict] = None, timeout: Optional[int] = None) -> Any:
        url = self._build_url(path)
        t = timeout or self.timeout
        try:
            logger.debug(f"POST {url} json={json_data} data={data}")
            resp = self.session.post(url, data=data, json=json_data, headers=headers, timeout=t)
            return self._handle_response(resp)
        except requests.exceptions.Timeout as e:
            logger.warning("Request timeout", exc_info=e)
            raise APITimeout("Request timed out") from e
        except requests.exceptions.ConnectionError as e:
            logger.warning("Connection error", exc_info=e)
            raise APIConnectionError("Network problem (DNS/Proxy/No Internet)") from e
        except requests.exceptions.RequestException as e:
            logger.error("Unhandled requests exception", exc_info=e)
            raise APIClientError(str(e)) from e
