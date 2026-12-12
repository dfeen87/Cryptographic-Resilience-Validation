"""The local, read-only Bitcoin Core Regtest observation and projection API."""

from ._client import BitcoinCoreAdapter as BitcoinCoreAdapter
from ._config import (
    BitcoinCoreConfig as BitcoinCoreConfig,
    CredentialProvider as CredentialProvider,
    RpcCredentials as RpcCredentials,
)
from ._errors import (
    AuthenticationError as AuthenticationError,
    BitcoinCoreError as BitcoinCoreError,
    RpcError as RpcError,
    RpcProtocolError as RpcProtocolError,
    RpcTransportError as RpcTransportError,
    SnapshotConsistencyError as SnapshotConsistencyError,
    UnsupportedNodeError as UnsupportedNodeError,
    UnsupportedWalletError as UnsupportedWalletError,
)
from ._observation import (
    OBSERVATION_SCHEMA_VERSION as OBSERVATION_SCHEMA_VERSION,
    WalletObservation as WalletObservation,
)
from ._projection import (
    DependencyProjection as DependencyProjection,
    OutputBinding as OutputBinding,
    project_dependency_inventory as project_dependency_inventory,
)

__all__ = [
    "AuthenticationError", "BitcoinCoreAdapter", "BitcoinCoreConfig", "BitcoinCoreError",
    "CredentialProvider", "DependencyProjection", "OBSERVATION_SCHEMA_VERSION", "OutputBinding",
    "RpcCredentials", "RpcError", "RpcProtocolError", "RpcTransportError", "SnapshotConsistencyError",
    "UnsupportedNodeError", "UnsupportedWalletError", "WalletObservation", "project_dependency_inventory",
]
