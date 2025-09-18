from __future__ import annotations

import json
import os
from typing import Any, Dict, Optional
from urllib.parse import urlencode, urljoin
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError

from .errors import ApiError, NotFoundError, ValidationError, UnauthorizedError


class TronIndexerClient:
    """
    Python client for the Tron Indexer API.

    Authentication: pass X-API-Key in headers (api_key).

    Base URLs from the spec:
      - http://localhost
      - https://cryptoenter.io (default)

    Example:
        client = TronIndexerClient(api_key="your-key")
        print(client.health())
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://cryptoenter.io",
        timeout: float = 30.0,
        user_agent: str = "cryptoenter-trx-sdk/0.1.0",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.getenv("CRYPTOENTER_API_KEY")
        self.timeout = timeout
        self.user_agent = user_agent

    # --------------- Internal helpers ---------------
    def _request(
        self,
        method: str,
        path: str,
        query: Optional[Dict[str, Any]] = None,
        json_body: Optional[Dict[str, Any]] = None,
    ) -> Any:
        if not path.startswith("/"):
            path = "/" + path
        url = self.base_url + path

        if query:
            # Remove keys with None values
            q = {k: v for k, v in query.items() if v is not None}
            if q:
                url = f"{url}?{urlencode(q)}"

        headers = {
            "Accept": "application/json",
            "User-Agent": self.user_agent,
        }
        if self.api_key:
            headers["X-API-Key"] = self.api_key

        data: Optional[bytes] = None
        if json_body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(json_body).encode("utf-8")

        req = Request(url=url, data=data, method=method.upper(), headers=headers)

        try:
            with urlopen(req, timeout=self.timeout) as resp:
                raw = resp.read()
                ctype = resp.headers.get("Content-Type", "")
                if "application/json" in ctype or raw.startswith(b"{"):
                    try:
                        return json.loads(raw.decode("utf-8"))
                    except json.JSONDecodeError:
                        return raw.decode("utf-8")
                # fallback: return text
                try:
                    return raw.decode("utf-8")
                except Exception:
                    return raw
        except HTTPError as e:
            payload: Dict[str, Any] | None = None
            try:
                body = e.read()
                payload = json.loads(body.decode("utf-8")) if body else None
            except Exception:
                payload = None

            message = None
            if payload and isinstance(payload, dict):
                # Try common fields
                message = (
                    payload.get("error")
                    or payload.get("message")
                    or payload.get("detail")
                )
            if message is None:
                message = e.reason or "Unexpected error"

            if e.code == 404:
                raise NotFoundError(message, payload)
            if e.code == 400:
                raise ValidationError(message, payload)
            if e.code in (401, 403):
                raise UnauthorizedError(message, payload)
            raise ApiError(e.code, message, payload)
        except URLError as e:
            raise ApiError(0, f"Network error: {e.reason}")

    # --------------- Info ---------------
    def health(self) -> Dict[str, Any]:
        """GET /api/v1/trx/health"""
        return self._request("GET", "/api/v1/trx/health")

    def get_node_info(self) -> Dict[str, Any]:
        """GET /api/v1/trx/info"""
        return self._request("GET", "/api/v1/trx/info")

    # --------------- Block ---------------
    def get_last_block(self) -> Dict[str, Any]:
        """GET /api/v1/trx/block/last"""
        return self._request("GET", "/api/v1/trx/block/last")

    def get_block_by_number(self, block_number: int) -> Dict[str, Any]:
        """GET /api/v1/trx/block/{blockNumber}"""
        return self._request("GET", f"/api/v1/trx/block/{int(block_number)}")

    def get_block_by_hash(self, block_hash: str) -> Dict[str, Any]:
        """GET /api/v1/trx/block/hash/{blockHash}"""
        return self._request("GET", f"/api/v1/trx/block/hash/{block_hash}")

    def get_latest_blocks(self, num: int) -> Dict[str, Any]:
        """GET /api/v1/trx/block/latest/{num}"""
        return self._request("GET", f"/api/v1/trx/block/latest/{int(num)}")

    # --------------- Transactions ---------------
    def get_transaction_by_hash(self, tx_hash: str) -> Dict[str, Any]:
        """GET /api/v1/trx/transactions/{hash}"""
        return self._request("GET", f"/api/v1/trx/transactions/{tx_hash}")

    # --------------- Address ---------------
    def get_transactions_by_address(
        self,
        address: str,
        page: Optional[int] = 1,
        per_page: Optional[int] = 20,
        currency: Optional[str] = "all",
    ) -> Dict[str, Any]:
        """GET /api/v1/trx/address/{address}/transactions"""
        return self._request(
            "GET",
            f"/api/v1/trx/address/{address}/transactions",
            query={
                "page": page,
                "per_page": per_page,
                "currency": currency,
            },
        )

    # --------------- Account ---------------
    def validate_address(self, address: str) -> Dict[str, Any]:
        """GET /api/v1/trx/account/{address}/validate"""
        return self._request("GET", f"/api/v1/trx/account/{address}/validate")

    def get_account(self, address: str) -> Dict[str, Any]:
        """GET /api/v1/trx/account/{address}"""
        return self._request("GET", f"/api/v1/trx/account/{address}")

    def get_account_balance(self, address: str) -> Dict[str, Any]:
        """GET /api/v1/trx/account/{address}/balance"""
        return self._request("GET", f"/api/v1/trx/account/{address}/balance")

    def create_address(self, mnemonic: Optional[str] = None) -> Dict[str, Any]:
        """POST /api/v1/trx/account/

        If mnemonic is None, server should create a random address.
        """
        body = {"mnemonic": mnemonic} if mnemonic else {}
        return self._request("POST", "/api/v1/trx/account/", json_body=body)

    def generate_private_key(self, mnemonic: str) -> Dict[str, Any]:
        """POST /api/v1/trx/account/privatekey"""
        return self._request(
            "POST", "/api/v1/trx/account/privatekey", json_body={"mnemonic": mnemonic}
        )

    def send_trx(self, private_key: str, to_address: str, amount: int) -> Dict[str, Any]:
        """POST /api/v1/trx/account/send

        amount in SUN (1 TRX = 1_000_000 SUN)
        """
        return self._request(
            "POST",
            "/api/v1/trx/account/send",
            json_body={
                "private_key": private_key,
                "to_address": to_address,
                "amount": int(amount),
            },
        )

    def send_usdt(
        self,
        private_key: str,
        to_address: str,
        amount: float,
        fee_limit: Optional[int] = None,
    ) -> Dict[str, Any]:
        """POST /api/v1/trx/account/send/usdt

        amount is USDT (decimal), fee_limit in SUN.
        """
        body: Dict[str, Any] = {
            "private_key": private_key,
            "to_address": to_address,
            "amount": float(amount),
        }
        if fee_limit is not None:
            body["fee_limit"] = int(fee_limit)
        return self._request("POST", "/api/v1/trx/account/send/usdt", json_body=body)

    # --------------- Webhooks ---------------
    def list_webhooks(self) -> Dict[str, Any]:
        """GET /api/v1/trx/webhooks"""
        return self._request("GET", "/api/v1/trx/webhooks")

    def create_webhook(
        self,
        coin: str,
        webhook_url: str,
        addresses: list[str],
        is_active: Optional[bool] = True,
    ) -> Dict[str, Any]:
        """POST /api/v1/trx/webhooks"""
        body = {
            "coin": coin,
            "webhook_url": webhook_url,
            "addresses": addresses,
        }
        if is_active is not None:
            body["is_active"] = bool(is_active)
        return self._request("POST", "/api/v1/trx/webhooks", json_body=body)

    def get_webhook(self, webhook_id: int) -> Dict[str, Any]:
        """GET /api/v1/trx/webhooks/{webhook}"""
        return self._request("GET", f"/api/v1/trx/webhooks/{int(webhook_id)}")

    def update_webhook(
        self,
        webhook_id: int,
        coin: str,
        webhook_url: str,
        addresses: list[str],
        is_active: Optional[bool] = None,
    ) -> Dict[str, Any]:
        """PUT /api/v1/trx/webhooks/{webhook}"""
        body: Dict[str, Any] = {
            "coin": coin,
            "webhook_url": webhook_url,
            "addresses": addresses,
        }
        if is_active is not None:
            body["is_active"] = bool(is_active)
        return self._request("PUT", f"/api/v1/trx/webhooks/{int(webhook_id)}", json_body=body)

    def delete_webhook(self, webhook_id: int) -> None:
        """DELETE /api/v1/trx/webhooks/{webhook}

        Returns None on success (204 expected).
        """
        # The API spec returns 204 No Content; we ignore the body
        self._request("DELETE", f"/api/v1/trx/webhooks/{int(webhook_id)}")
        return None
