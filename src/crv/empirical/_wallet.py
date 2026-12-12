"""Explicit local-only authorized watch-only mainnet observation."""

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json

from .._contract import Document, Input, canonical, read_document
from ..adapters.bitcoin_core import BitcoinCoreConfig, CredentialProvider
from ..adapters.bitcoin_core._client import _collect_wallet, _script_records
from ..adapters.bitcoin_core._observation import _digest, _validate_observation
from ..exceptions import ValidationError
from ..exposure import CryptographicEvidence, ThreatModel
from ._eligibility import ChainContext
from ._measure import WalletMeasurement, _measure_wallet


@dataclass(frozen=True, kw_only=True)
class AuthorizedMainnetWalletConfig(BitcoinCoreConfig):
    """Explicit opt-in with operator authorization and declared restricted identity."""

    network: str = "main"
    port: int = 8332
    mainnet_opt_in: bool = False
    owner_authorized: bool = False
    dedicated_restricted_identity: bool = False

    def __post_init__(self):
        self._validate_endpoint("main")
        if (self.mainnet_opt_in is not True or self.owner_authorized is not True
                or self.dedicated_restricted_identity is not True):
            raise ValidationError("Mainnet measurement requires explicit opt-in, owner authorization and a restricted RPC identity")


@dataclass(frozen=True, init=False)
class MainnetWalletEvidence(CryptographicEvidence):
    """Phase 8C commitment evidence tied to one explicit mainnet observation."""

    def __init__(self, source: Input):
        self._initialize(source, "empirical_wallet_evidence")


@dataclass(frozen=True, init=False)
class AuthorizedWalletObservation:
    """Sensitive local observation, with raw script access kept in a separate method."""

    _json: str = field(repr=False)
    _evidence: str | None = field(repr=False, default=None)

    def __init__(self, source: Input):
        doc = read_document(source, "mainnet_wallet_observation")
        _validate_observation(doc)
        node = doc["content"]["node"]
        ChainContext("main", node["height"], node["best_block_hash"], doc["median_time_past"], "modern")
        object.__setattr__(self, "_json", canonical(doc))

    @property
    def content_digest(self) -> str:
        return self.to_local_dict()["content_digest"]

    def to_local_dict(self) -> Document:
        return json.loads(self._json)

    def to_local_json(self) -> str:
        return self._json

    def local_evidence(self) -> MainnetWalletEvidence:
        """Return separately retained, locally sensitive evidence for this observation."""
        source = self._evidence
        if source is None:
            return MainnetWalletEvidence({"schema_version": "1.0.0", "contract": "empirical_wallet_evidence",
                                          "network": "main", "observation_digest": self.content_digest, "records": []})
        return MainnetWalletEvidence(source)

    def assess(self, *, threat_model: ThreatModel, evidence: MainnetWalletEvidence | None = None) -> WalletMeasurement:
        if evidence is not None and type(evidence) is not MainnetWalletEvidence:
            raise ValidationError("Mainnet wallet measurement requires mainnet-bound cryptographic evidence")
        doc = self.to_local_dict()
        node = doc["content"]["node"]
        context = ChainContext("main", node["height"], node["best_block_hash"], doc["median_time_past"], "modern")
        return _measure_wallet(doc["content_digest"], doc["content"]["outputs"], evidence or self.local_evidence(),
                               context, threat_model, profile="authorized_wallet", time_source="cross_checked_core_tip")


class AuthorizedMainnetWalletAdapter:
    """A five-read-method, loopback-only Mainnet profile for an operator-selected wallet."""

    def __init__(self, config: AuthorizedMainnetWalletConfig, credential_provider: CredentialProvider):
        if type(config) is not AuthorizedMainnetWalletConfig or not callable(credential_provider):
            raise ValidationError("The mainnet wallet adapter requires an explicit authorized configuration and provider")
        self._config = config
        self._credentials = credential_provider

    def observe_wallet(self, *, include_script_evidence: bool = False) -> AuthorizedWalletObservation:
        """Observe the dedicated wallet, with optional separate local script evidence."""
        if type(include_script_evidence) is not bool:
            raise ValidationError("Local script evidence requires an explicit boolean choice")
        content, listed, tip = _collect_wallet(self._config, self._credentials)
        doc = {"schema_version": "1.0.0", "contract": "mainnet_wallet_observation", "network": "main",
               "profile": "authorized_wallet", "source_type": "bitcoin_core_rpc",
               "server_restriction": "operator_declared_unverified", "median_time_past": tip.median_time_past,
               "content": content, "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        doc["content_digest"] = _digest(doc)
        observation = AuthorizedWalletObservation(doc)
        if include_script_evidence:
            raw = MainnetWalletEvidence({"schema_version": "1.0.0", "contract": "empirical_wallet_evidence",
                                        "network": "main", "observation_digest": observation.content_digest,
                                        "records": _script_records(listed)})
            object.__setattr__(observation, "_evidence", raw.to_local_json())
        return observation
