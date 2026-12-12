"""Sanitized exceptions for the Bitcoin Core observation boundary."""

from ...exceptions import AssessmentError


class BitcoinCoreError(AssessmentError):
    """Base class for Bitcoin Core adapter errors."""


class AuthenticationError(BitcoinCoreError):
    """The credential provider failed or the node denied authentication or access."""


class RpcTransportError(BitcoinCoreError):
    """The loopback HTTP exchange failed within its retry budget."""


class RpcProtocolError(BitcoinCoreError):
    """The endpoint returned an invalid or unsupported HTTP or JSON-RPC response."""


class RpcError(BitcoinCoreError):
    """Bitcoin Core reported an RPC application error."""

    def __init__(self, code: int):
        super().__init__("Bitcoin Core rejected a read-only RPC request")
        self.code = code


class UnsupportedNodeError(BitcoinCoreError):
    """The reported node version or network is outside the supported profile."""


class UnsupportedWalletError(BitcoinCoreError):
    """The required watch-only descriptor wallet capability was not established."""


class SnapshotConsistencyError(BitcoinCoreError):
    """Eligible node, wallet and output observations did not agree."""

    def __init__(self, reason: str):
        super().__init__("Bitcoin Core snapshot consistency could not be established")
        self.reason = reason
