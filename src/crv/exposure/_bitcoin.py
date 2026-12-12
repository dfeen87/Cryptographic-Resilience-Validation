"""Bounded, public-data Bitcoin commitments and script-template recognition."""

from dataclasses import dataclass, field
from hashlib import new, sha256

from ..adapters.bitcoin_core._client import _family
from ..exceptions import ValidationError

_P = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEFFFFFC2F
_N = 0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141
_G = (0x79BE667EF9DCBBAC55A06295CE870B07029BFCDB2DCE28D959F2815B16F81798,
      0x483ADA7726A3C4655DA4FBFC0E1108A8FD17B448A68554199C47D08FFB10D4B8)
_Point = tuple[int, int] | None


def sha256d(data: bytes) -> bytes:
    return sha256(sha256(data).digest()).digest()


def hash160(data: bytes) -> bytes:
    # RIPEMD-160 is available in the OpenSSL-backed Python build used in CI.
    try:
        return new("ripemd160", sha256(data).digest(), usedforsecurity=False).digest()
    except ValueError:
        raise ValidationError("This Python build does not provide RIPEMD-160") from None


def digest(data: bytes) -> str:
    return "sha256:" + sha256(data).hexdigest()


def lift_x(key: bytes) -> _Point:
    if len(key) != 32:
        return None
    x = int.from_bytes(key, "big")
    if x >= _P:
        return None
    yy = (pow(x, 3, _P) + 7) % _P
    y = pow(yy, (_P + 1) // 4, _P)
    if pow(y, 2, _P) != yy:
        return None
    return x, _P - y if y & 1 else y


def sec1(key: bytes) -> _Point:
    if len(key) not in (33, 65):
        return None
    point = lift_x(key[1:33])
    if point is None:
        return None
    x, y = point
    if len(key) == 33 and key[0] in (2, 3):
        return x, _P - y if key[0] == 3 else y
    if len(key) == 65 and key[0] == 4:
        encoded = int.from_bytes(key[33:], "big")
        if encoded in (y, _P - y):
            return x, encoded
    return None


def _add(left: _Point, right: _Point) -> _Point:
    if left is None or right is None:
        return left if right is None else right
    x1, y1 = left
    x2, y2 = right
    if x1 == x2:
        if (y1 + y2) % _P == 0:
            return None
        slope = 3 * x1 * x1 * pow(2 * y1, -1, _P)
    else:
        slope = (y2 - y1) * pow(x2 - x1, -1, _P)
    x3 = (slope * slope - x1 - x2) % _P
    return x3, (slope * (x1 - x3) - y1) % _P


def _multiply_generator(scalar: int) -> _Point:
    point: _Point = None
    step: _Point = _G
    while scalar:
        if scalar & 1:
            point = _add(point, step)
        scalar >>= 1
        step = _add(step, step)
    return point


def _compact(n: int) -> bytes:
    return bytes([n]) if n < 253 else b"\xfd" + n.to_bytes(2, "little")


def _tagged(tag: bytes, payload: bytes) -> bytes:
    prefix = sha256(tag).digest()
    return sha256(prefix + prefix + payload).digest()


def tapleaf(output_key: bytes, script: bytes, control: bytes) -> tuple[int, bytes]:
    """Verify a BIP341 control block for one leaf and return its version and hash."""
    if not 33 <= len(control) <= 33 + 32 * 16 or (len(control) - 33) % 32:
        raise ValidationError("Taproot control block is outside the supported depth or encoding")
    internal = control[1:33]
    point = lift_x(internal)
    if point is None:
        raise ValidationError("Taproot control block internal key is invalid")
    version = control[0] & 0xFE
    leaf = _tagged(b"TapLeaf", bytes([version]) + _compact(len(script)) + script)
    root = leaf
    for index in range(33, len(control), 32):
        other = control[index:index + 32]
        root = _tagged(b"TapBranch", min(root, other) + max(root, other))
    tweak = int.from_bytes(_tagged(b"TapTweak", internal + root), "big")
    adjusted = None if tweak >= _N else _add(point, _multiply_generator(tweak))
    if adjusted is None or adjusted[0].to_bytes(32, "big") != output_key or adjusted[1] % 2 != control[0] % 2:
        raise ValidationError("Taproot leaf commitment does not match the observed output")
    return version, leaf


def _direct_pushes(script: bytes, start: int = 0) -> tuple[bytes, ...] | None:
    pushes = []
    while start < len(script):
        length = script[start]
        if not 1 <= length <= 75 or start + 1 + length > len(script):
            return None
        pushes.append(script[start + 1:start + 1 + length])
        start += 1 + length
    return tuple(pushes)


@dataclass(frozen=True)
class Policy:
    name: str
    threshold: int
    signature: str
    keys: tuple[bytes, ...] = field(default=(), repr=False)
    key_hash: bytes | None = field(default=None, repr=False)
    compressed: bool = False
    locktime: int | None = None


def _locktime(script: bytes) -> tuple[int, bytes] | None:
    # Minimal positive ScriptNum, CHECKLOCKTIMEVERIFY, DROP.
    if not script:
        return None
    first = script[0]
    if 0x51 <= first <= 0x60:
        size, value = 1, first - 0x50
    elif 1 <= first <= 5 and len(script) > first:
        data = script[1:1 + first]
        if data[-1] & 0x80 or (data[-1] == 0 and (len(data) == 1 or not data[-2] & 0x80)):
            return None
        size, value = first + 1, int.from_bytes(data, "little")
        if not 17 <= value <= 0xFFFFFFFF:
            return None
    else:
        return None
    return (value, script[size + 2:]) if script[size:size + 2] == b"\xb1\x75" else None


def family(script: bytes) -> str:
    name = _family(script)
    # Track the template even if public-key validity or threshold analysis fails.
    if (len(script) > 3 and 0x51 <= script[0] <= 0x60
            and 0x51 <= script[-2] <= 0x60 and script[-1] == 0xAE):
        return "bare_multisig"
    return name


def policy(script: bytes, *, witness: bool = False, tapscript: bool = False) -> Policy | None:
    lock = _locktime(script)
    if lock:
        value, inner = lock
        result = _single(inner, witness=witness, tapscript=tapscript)
        if result and result.keys:
            return Policy("timelocked_single_signature", 1, result.signature, result.keys, locktime=value)
        return None
    single = _single(script, witness=witness, tapscript=tapscript)
    if single is not None or tapscript or family(script) != "bare_multisig":
        return single
    keys = _direct_pushes(script[1:-2])
    threshold, count = script[0] - 0x50, script[-2] - 0x50
    if keys is None or not 1 <= threshold <= count == len(keys):
        return None
    points = [sec1(key) for key in keys]
    if any(point is None for point in points) or len(set(points)) != count:
        return None
    if witness and any(len(key) != 33 for key in keys):
        return None
    return Policy("threshold_multisig", threshold, "ecdsa", keys)


def _single(script: bytes, *, witness: bool, tapscript: bool) -> Policy | None:
    if tapscript:
        if len(script) == 34 and script[0] == 0x20 and script[-1] == 0xAC and lift_x(script[1:-1]):
            return Policy("single_signature", 1, "schnorr", (script[1:-1],))
        return None
    name = family(script)
    if name == "p2pk":
        key = script[1:-1]
        if sec1(key) and (not witness or len(key) == 33):
            return Policy("single_signature", 1, "ecdsa", (key,))
    elif name == "p2pkh":
        return Policy("single_signature", 1, "ecdsa", key_hash=script[3:-2], compressed=witness)
    elif name == "p2wpkh" and not witness:
        return Policy("single_signature", 1, "ecdsa", key_hash=script[2:], compressed=True)
    return None


@dataclass
class _Reader:
    data: bytes = field(repr=False)
    index: int = 0

    def take(self, length: int) -> bytes:
        end = self.index + length
        if end > len(self.data):
            raise ValidationError("Truncated historical transaction")
        value = self.data[self.index:end]
        self.index = end
        return value

    def size(self, cap: int) -> int:
        n = self.take(1)[0]
        if n >= 253:
            value = int.from_bytes(self.take({253: 2, 254: 4, 255: 8}[n]), "little")
            if value < {253: 253, 254: 1 << 16, 255: 1 << 32}[n]:
                raise ValidationError("Non-minimal transaction CompactSize")
            n = value
        if n > cap:
            raise ValidationError("Historical transaction exceeds the parsing profile")
        return n


def historical_key(raw: bytes, vin: int) -> tuple[bytes, bytes]:
    """Extract a two-push legacy scriptSig key and the base-serialization txid."""
    reader = _Reader(raw)
    version = reader.take(4)
    witness = raw[4:5] == b"\x00"
    if witness and reader.take(2) != b"\x00\x01":
        raise ValidationError("Unsupported historical transaction witness encoding")
    beginning = reader.index
    count = reader.size(128)
    if not 0 <= vin < count:
        raise ValidationError("Historical evidence input index is out of range")
    candidate = b""
    for index in range(count):
        reader.take(36)
        script = reader.take(reader.size(10_000))
        reader.take(4)
        if index == vin:
            candidate = script
    outputs = reader.size(128)
    if not outputs:
        raise ValidationError("Historical transaction has no outputs")
    for _ in range(outputs):
        reader.take(8)
        reader.take(reader.size(10_000))
    end = reader.index
    if witness:
        has_witness = False
        for _ in range(count):
            items = reader.size(128)
            has_witness |= bool(items)
            for _ in range(items):
                reader.take(reader.size(10_000))
        if not has_witness:
            raise ValidationError("Historical transaction has a superfluous witness marker")
    locktime = reader.take(4)
    if reader.index != len(raw):
        raise ValidationError("Historical transaction has trailing bytes")
    items = _direct_pushes(candidate)
    if items is None or len(items) != 2 or not sec1(items[1]):
        raise ValidationError("Historical evidence requires a legacy two-push scriptSig with a valid SEC1 key")
    return items[1], sha256d(version + raw[beginning:end] + locktime)


def verify_tip_inclusion(txid: bytes, proof: dict, observed_tip: str) -> None:
    """Verify a txid Merkle path relative to the tip named by the observation."""
    header = bytes.fromhex(proof["header"])
    if sha256d(header)[::-1].hex() != observed_tip:
        raise ValidationError("Historical transaction proof is not tied to the observed chain tip")
    index, width = proof["tx_index"], proof["tx_count"]
    if index >= width:
        raise ValidationError("Historical transaction proof index is out of range")
    node = txid
    for encoded in proof["branch"]:
        other = bytes.fromhex(encoded)[::-1]
        right_missing = index % 2 == 0 and index + 1 == width
        if width == 1 or (node == other) != right_missing:
            raise ValidationError("Ambiguous or malformed historical transaction Merkle branch")
        node = sha256d(other + node if index & 1 else node + other)
        index, width = index // 2, (width + 1) // 2
    if width != 1 or node != header[36:68]:
        raise ValidationError("Historical transaction proof does not match the block Merkle root")
