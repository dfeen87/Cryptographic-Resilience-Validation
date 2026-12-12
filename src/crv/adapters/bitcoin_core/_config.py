"""Configuration for an explicitly scoped, local Regtest connection."""

from dataclasses import dataclass, field
from math import isfinite
import re
from typing import Callable, TypeAlias

from ...exceptions import ValidationError

_WALLET_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
_ALIAS = re.compile(r"[A-Za-z][A-Za-z0-9._-]{0,39}")


@dataclass(frozen=True)
class BitcoinCoreConfig:
    """An exact loopback endpoint and a wallet selected by its local Core name."""

    wallet_name: str = field(repr=False)
    wallet_alias: str = "wallet"
    host: str = "127.0.0.1"
    port: int = 18443
    network: str = "regtest"
    connect_timeout: float = 3.0
    read_timeout: float = 4.0
    collection_timeout: float = 30.0

    def __post_init__(self):
        self._validate_endpoint("regtest")

    def _validate_endpoint(self, expected_network: str) -> None:
        if type(self.host) is not str or self.host not in ("127.0.0.1", "::1"):
            raise ValidationError("Bitcoin Core requires a literal loopback host")
        if type(self.port) is not int or not 1 <= self.port <= 65535:
            raise ValidationError("Invalid Bitcoin Core RPC port")
        if type(self.network) is not str or self.network != expected_network:
            raise ValidationError("Bitcoin Core network does not match the selected adapter profile")
        if type(self.wallet_name) is not str or not _WALLET_NAME.fullmatch(self.wallet_name):
            raise ValidationError("Use a simple Bitcoin Core wallet name without path segments")
        if type(self.wallet_alias) is not str or not _ALIAS.fullmatch(self.wallet_alias):
            raise ValidationError("Use a short non-sensitive ASCII wallet alias")
        for timeout in (self.connect_timeout, self.read_timeout):
            if type(timeout) not in (int, float) or not 0.05 <= timeout <= 10 or not isfinite(timeout):
                raise ValidationError("RPC timeouts must be between 0.05 and 10 seconds")
        if type(self.collection_timeout) not in (int, float) or not 0.05 <= self.collection_timeout <= 120:
            raise ValidationError("RPC collection deadline must be between 0.05 and 120 seconds")


@dataclass(frozen=True)
class RpcCredentials:
    """Basic authentication for a dedicated local RPC identity."""

    username: str = field(repr=False)
    password: str = field(repr=False)

    def __post_init__(self):
        if not all(type(value) is str and 1 <= len(value) <= 256
                   and all(33 <= ord(char) <= 126 for char in value)
                   for value in (self.username, self.password)) or ":" in self.username:
            raise ValidationError("Invalid Bitcoin Core RPC credentials")


CredentialProvider: TypeAlias = Callable[[], RpcCredentials]
