"""The fixed JSON-RPC 2.0 capability profile for Bitcoin Core 30.2."""

from base64 import b64encode
from decimal import Decimal, InvalidOperation
import http.client
from itertools import count
import json
import re
import socket
from threading import Timer
from time import monotonic

from ..._contract import canonical
from ...exceptions import ResourceLimitError
from ._config import BitcoinCoreConfig, CredentialProvider, RpcCredentials
from ._errors import AuthenticationError, RpcError, RpcProtocolError, RpcTransportError

CORE_VERSION = 300200
RPC_PROFILE = "bitcoin-core-30.2-jsonrpc-2-readonly"
MAX_OUTPUTS = 64
MAX_RESPONSE_BYTES = 1_048_576
MAX_CONFIRMATIONS = (1 << 31) - 1
MAX_VOUT = (1 << 32) - 1
HEX_32 = re.compile(r"[0-9a-f]{64}")
_NO_ARGS = {"getblockchaininfo": False, "getnetworkinfo": False, "getwalletinfo": True}
_LIST_PARAMS = [0, MAX_CONFIRMATIONS, [], True, {"maximumCount": MAX_OUTPUTS + 1, "include_immature_coinbase": True}]


class _RetryableHttpError(Exception):
    pass


def _endpoint(method: str, params: list) -> bool:
    """Return wallet scope only for an allowed method with its exact request profile."""
    if type(method) is not str:
        raise RpcProtocolError("RPC method is outside the read-only profile")
    if method in _NO_ARGS and type(params) is list and not params:
        return _NO_ARGS[method]
    if method == "listunspent" and type(params) is list:
        try:
            if canonical(params) == canonical(_LIST_PARAMS):
                return True
        except (ValueError, TypeError, RecursionError):
            pass
    if method == "gettxout" and type(params) is list and len(params) == 3:
        txid, vout, include_mempool = params
        if (type(txid) is str and HEX_32.fullmatch(txid)
                and type(vout) is int and 0 <= vout <= MAX_VOUT and include_mempool is True):
            return False
    raise RpcProtocolError("RPC method or parameters are outside the read-only profile")


def _unique(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise RpcProtocolError("Bitcoin Core response contained a duplicate JSON field")
        result[key] = value
    return result


def _integer(token: str) -> int:
    if len(token) > 20 or token == "-0":
        raise RpcProtocolError("Bitcoin Core response contained an invalid integer")
    return int(token)


def _decimal(token: str) -> Decimal:
    if len(token) > 64:
        raise RpcProtocolError("Bitcoin Core response contained an oversized number")
    value = Decimal(token)
    if not value.is_finite() or abs(value.as_tuple().exponent) > 128:
        raise RpcProtocolError("Bitcoin Core response contained an out-of-range decimal")
    return value


def _reject_constant(_: str):
    raise RpcProtocolError("Bitcoin Core response contained a non-JSON number")


def _decode(raw: bytes, expected_id: int) -> object:
    try:
        response = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_int=_integer,
                              parse_float=_decimal, parse_constant=_reject_constant)
    except (UnicodeError, ValueError, RecursionError, InvalidOperation):
        raise RpcProtocolError("Bitcoin Core response was not valid UTF-8 JSON") from None
    if (type(response) is not dict or response.get("jsonrpc") != "2.0"
            or type(response.get("id")) is not int or response["id"] != expected_id):
        raise RpcProtocolError("Bitcoin Core response version or request ID did not match")
    if response.keys() == {"jsonrpc", "id", "result"}:
        return response["result"]
    if response.keys() == {"jsonrpc", "id", "error"}:
        error = response["error"]
        if (type(error) is dict and type(error.get("code")) is int
                and -(1 << 31) <= error["code"] < (1 << 31) and type(error.get("message")) is str
                and not error.keys() - {"code", "message", "data"}):
            raise RpcError(error["code"])
    raise RpcProtocolError("Bitcoin Core returned an invalid JSON-RPC result or error envelope")


class _RpcClient:
    """RPC transport with fixed endpoints, sanitized failures and no redirects."""

    def __init__(self, config: BitcoinCoreConfig, credentials: CredentialProvider):
        self._config = config
        self._deadline = monotonic() + config.collection_timeout
        self._wallet_path = f"/wallet/{config.wallet_name}"
        self._ids = count(1)
        try:
            identity = credentials()
            if type(identity) is not RpcCredentials:
                raise TypeError
            if config.network == "main" and identity.username == "__cookie__":
                raise TypeError
            value = f"{identity.username}:{identity.password}".encode("ascii")
        except Exception:
            raise AuthenticationError("Bitcoin Core RPC credential provider failed") from None
        self._authorization = "Basic " + b64encode(value).decode("ascii")

    def _remaining(self) -> float:
        remaining = self._deadline - monotonic()
        if remaining <= 0:
            raise ResourceLimitError("Bitcoin Core observation collection deadline exceeded")
        return remaining

    def call(self, method: str, params: list | None = None) -> object:
        params = [] if params is None else params
        wallet = _endpoint(method, params)
        target = self._wallet_path if wallet else "/"
        for _ in range(2):
            self._remaining()
            request_id = next(self._ids)
            body = canonical({"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}).encode("ascii")
            if len(body) > 1024:
                raise ResourceLimitError("Bitcoin Core RPC request exceeds the size limit")
            try:
                result = _decode(self._exchange(target, body), request_id)
                self._remaining()
                return result
            except (OSError, http.client.HTTPException, _RetryableHttpError):
                self._remaining()
        raise RpcTransportError("Bitcoin Core RPC exchange failed on both attempts")

    def unspent(self) -> object:
        return self.call("listunspent", _LIST_PARAMS)

    def _exchange(self, target: str, body: bytes) -> bytes:
        headers = {"Authorization": self._authorization, "Content-Type": "application/json",
                   "Accept": "application/json", "Connection": "close"}
        config = self._config
        timeout = min(config.connect_timeout, self._remaining())
        con = http.client.HTTPConnection(config.host, config.port, timeout=timeout)
        timer = None
        try:
            con.connect()
            connection_socket = con.sock
            remaining = self._remaining()
            connection_socket.settimeout(min(config.read_timeout, remaining))

            def interrupt():
                try:
                    connection_socket.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass

            timer = Timer(remaining, interrupt)
            timer.daemon = True
            timer.start()
            con.request("POST", target, body=body, headers=headers)
            response = con.getresponse()
            try:
                if response.status in (401, 403):
                    raise AuthenticationError("Bitcoin Core RPC authentication or access was denied")
                if response.status == 503:
                    raise _RetryableHttpError
                if response.status != 200:
                    raise RpcProtocolError("Bitcoin Core returned an unsupported HTTP status")
                if (len(response.headers.get_all("Content-Type", ())) != 1
                        or response.headers.get_content_type() != "application/json"
                        or response.headers.get_all("Transfer-Encoding")
                        or response.headers.get_all("Content-Encoding")):
                    raise RpcProtocolError("Bitcoin Core response framing or content type is unsupported")
                lengths = response.headers.get_all("Content-Length", ())
                if len(lengths) != 1 or not re.fullmatch(r"[0-9]{1,10}", lengths[0]):
                    raise RpcProtocolError("Bitcoin Core response length is invalid or ambiguous")
                length = int(lengths[0])
                if length > MAX_RESPONSE_BYTES:
                    raise ResourceLimitError("Bitcoin Core RPC response exceeds the size limit")
                payload = response.read(length)
                if len(payload) != length:
                    raise http.client.IncompleteRead(b"", length - len(payload))
                return payload
            finally:
                response.close()
        finally:
            if timer is not None:
                timer.cancel()
            con.close()
