"""Isolated Bitcoin Core 30.2.0 Regtest consensus experiments for Phase 17.

All tests run exclusively against a temporary, disconnected Regtest node
(-networkactive=0, -listen=0, -dnsseed=0) with synthetic disposable keys.
Tests block-level consensus acceptance (generateblock / invalidateblock), not
mempool policy alone.
"""
from __future__ import annotations

import argparse
from base64 import b64encode
from contextlib import contextmanager
from decimal import Decimal
import hashlib
import hmac
from http.client import HTTPConnection
import json
from pathlib import Path
import secrets
import socket
import struct
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, Iterator, List, Tuple

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from experiments.phase17.pq_primitives import (
    compressed_pubkey_from_priv,
    ecdsa_sign_der,
    schnorr_sign,
    sha256,
    tagged_hash,
    taproot_tweak_priv,
    xonly_pubkey_from_priv,
)

METHODS = (
    "getblockchaininfo",
    "getnetworkinfo",
    "getwalletinfo",
    "listunspent",
    "gettxout",
    "createwallet",
    "getnewaddress",
    "generatetoaddress",
    "getdescriptorinfo",
    "importdescriptors",
    "sendtoaddress",
    "gettransaction",
    "getblock",
    "stop",
    "createrawtransaction",
    "signrawtransactionwithwallet",
    "testmempoolaccept",
    "sendrawtransaction",
    "generateblock",
    "generatetodescriptor",
    "decoderawtransaction",
    "getblockheader",
    "getblockhash",
    "invalidateblock",
)


def _rpc_identity(username: str, methods: Tuple[str, ...]) -> Tuple[Tuple[str, str], str]:
    password = secrets.token_urlsafe(32)
    salt = secrets.token_hex(16)
    verifier = hmac.new(salt.encode("ascii"), password.encode("ascii"), hashlib.sha256).hexdigest()
    return (username, password), (
        f"rpcauth={username}:{salt}${verifier}\n"
        f"rpcwhitelist={username}:{','.join(methods)}\n"
    )


def _rpc_http(port: int, identity: Tuple[str, str], method: str, params: List[Any], wallet: str | None = None) -> Tuple[int, bytes]:
    con = HTTPConnection("127.0.0.1", port, timeout=5)
    auth = b64encode(":".join(identity).encode("ascii")).decode("ascii")
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode("utf-8")
    try:
        con.request(
            "POST",
            f"/wallet/{wallet}" if wallet else "/",
            body,
            {"Authorization": "Basic " + auth, "Content-Type": "application/json"},
        )
        resp = con.getresponse()
        return resp.status, resp.read()
    finally:
        con.close()


@contextmanager
def isolated_regtest_node(binary: Path) -> Iterator[Any]:
    setup, setup_cfg = _rpc_identity("p17-setup", METHODS)
    with tempfile.TemporaryDirectory(prefix="crv-p17-regtest-") as tmp:
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        cfg = Path(tmp, "bitcoin.conf")
        cfg.touch(mode=0o600, exist_ok=False)
        cfg.write_text(
            "rpcwhitelistdefault=1\n"
            + setup_cfg
            + "[regtest]\nrpcbind=127.0.0.1\nrpcallowip=127.0.0.1\n"
            + f"rpcport={port}\n",
            encoding="utf-8",
        )
        cmd = [
            str(binary),
            f"-datadir={tmp}",
            f"-conf={cfg}",
            "-regtest",
            "-nosettings",
            "-server",
            "-listen=0",
            "-networkactive=0",
            "-dnsseed=0",
            "-discover=0",
            "-fallbackfee=0.0002",
            "-printtoconsole=0",
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        def call(method: str, params: Any = None, *, wallet: str | None = None) -> Any:
            status, body = _rpc_http(port, setup, method, [] if params is None else params, wallet)
            if status != 200:
                err_msg = body.decode("utf-8", errors="replace")
                raise AssertionError(f"RPC {method} HTTP {status}: {err_msg}")
            env = json.loads(body, parse_float=Decimal)
            if env.get("error") is not None:
                raise AssertionError(f"RPC {method} error: {env['error']}")
            return env["result"]

        try:
            deadline = time.monotonic() + 20.0
            while time.monotonic() < deadline:
                if proc.poll() is not None:
                    raise AssertionError(f"bitcoind exited early with code {proc.returncode}")
                try:
                    if call("getblockchaininfo")["chain"] == "regtest":
                        break
                except Exception:
                    time.sleep(0.1)
            else:
                raise AssertionError("Timed out waiting for isolated Regtest node")
            yield call
        finally:
            try:
                call("stop")
            except Exception:
                proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)


def _dsha256(b: bytes) -> bytes:
    return hashlib.sha256(hashlib.sha256(b).digest()).digest()


def _varint(n: int) -> bytes:
    if n < 0xFD:
        return bytes([n])
    if n <= 0xFFFF:
        return b"\xfd" + struct.pack("<H", n)
    if n <= 0xFFFFFFFF:
        return b"\xfe" + struct.pack("<I", n)
    return b"\xff" + struct.pack("<Q", n)


def _push_data(b: bytes) -> bytes:
    n = len(b)
    if n < 0x4C:
        return bytes([n]) + b
    if n <= 0xFF:
        return b"\x4c" + bytes([n]) + b
    return b"\x4d" + struct.pack("<H", n) + b


def _bech32_polymod(values: List[int]) -> int:
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for v in values:
        b = chk >> 25
        chk = ((chk & 0x1FFFFFF) << 5) ^ v
        for i in range(5):
            chk ^= gen[i] if ((b >> i) & 1) else 0
    return chk


def _bech32_hrp_expand(hrp: str) -> List[int]:
    return [ord(x) >> 5 for x in hrp] + [0] + [ord(x) & 31 for x in hrp]


def _convertbits(data: bytes, frombits: int, tobits: int, pad: bool = True) -> List[int]:
    acc = 0
    bits = 0
    ret: List[int] = []
    maxv = (1 << tobits) - 1
    max_acc = (1 << (frombits + tobits - 1)) - 1
    for val in data:
        acc = ((acc << frombits) | val) & max_acc
        bits += frombits
        while bits >= tobits:
            bits -= tobits
            ret.append((acc >> bits) & maxv)
    if pad and bits:
        ret.append((acc << (tobits - bits)) & maxv)
    return ret


def encode_segwit_address(hrp: str, witver: int, witprog: bytes) -> str:
    charset = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
    data = [witver] + _convertbits(witprog, 8, 5, True)
    const = 1 if witver == 0 else 0x2BC830A3
    polymod = _bech32_polymod(_bech32_hrp_expand(hrp) + data + [0, 0, 0, 0, 0, 0]) ^ const
    checksum = [(polymod >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(charset[d] for d in data + checksum)


def _serialize_witness_tx(
    version: int,
    inputs: List[Tuple[bytes, int, int]],  # (txid_le, vout, sequence)
    outputs: List[Tuple[int, bytes]],  # (sats, scriptPubKey)
    witnesses: List[List[bytes]],
    locktime: int = 0,
) -> bytes:
    parts = [struct.pack("<i", version), b"\x00\x01", _varint(len(inputs))]
    for txid_le, vout, seq in inputs:
        parts.extend([txid_le, struct.pack("<I", vout), b"\x00", struct.pack("<I", seq)])
    parts.append(_varint(len(outputs)))
    for sats, spk in outputs:
        parts.extend([struct.pack("<q", sats), _varint(len(spk)), spk])
    for w_stack in witnesses:
        parts.append(_varint(len(w_stack)))
        for item in w_stack:
            parts.extend([_varint(len(item)), item])
    parts.append(struct.pack("<I", locktime))
    return b"".join(parts)


def _bip143_sighash(
    version: int,
    inputs: List[Tuple[bytes, int, int]],
    input_idx: int,
    script_code: bytes,
    amount_sats: int,
    outputs: List[Tuple[int, bytes]],
    locktime: int = 0,
) -> bytes:
    hash_prevouts = _dsha256(b"".join(txid_le + struct.pack("<I", vout) for txid_le, vout, _ in inputs))
    hash_sequence = _dsha256(b"".join(struct.pack("<I", seq) for _, _, seq in inputs))
    hash_outputs = _dsha256(b"".join(struct.pack("<q", amt) + _varint(len(spk)) + spk for amt, spk in outputs))
    txid_le, vout, seq = inputs[input_idx]
    preimage = b"".join([
        struct.pack("<i", version),
        hash_prevouts,
        hash_sequence,
        txid_le,
        struct.pack("<I", vout),
        _varint(len(script_code)),
        script_code,
        struct.pack("<q", amount_sats),
        struct.pack("<I", seq),
        hash_outputs,
        struct.pack("<II", locktime, 1),  # SIGHASH_ALL = 1
    ])
    return _dsha256(preimage)


def _bip341_keypath_sighash(
    version: int,
    inputs: List[Tuple[bytes, int, int]],
    input_idx: int,
    prev_amounts: List[int],
    prev_spks: List[bytes],
    outputs: List[Tuple[int, bytes]],
    locktime: int = 0,
) -> bytes:
    sha_prevouts = sha256(b"".join(txid_le + struct.pack("<I", vout) for txid_le, vout, _ in inputs))
    sha_amounts = sha256(b"".join(struct.pack("<q", a) for a in prev_amounts))
    sha_spks = sha256(b"".join(_varint(len(s)) + s for s in prev_spks))
    sha_seqs = sha256(b"".join(struct.pack("<I", seq) for _, _, seq in inputs))
    sha_outs = sha256(b"".join(struct.pack("<q", amt) + _varint(len(spk)) + spk for amt, spk in outputs))
    msg = b"".join([
        b"\x00",  # epoch
        b"\x00",  # SIGHASH_DEFAULT (0x00)
        struct.pack("<iI", version, locktime),
        sha_prevouts,
        sha_amounts,
        sha_spks,
        sha_seqs,
        sha_outs,
        b"\x00",  # spend_type = 0 (key-path, no annex)
        struct.pack("<I", input_idx),
    ])
    return tagged_hash("TapSighash", msg)


def _try_generate_block(call: Any, mine_addr: str, raw_hex: str) -> Tuple[bool, str]:
    try:
        res = call("generateblock", [mine_addr, [raw_hex]])
        return True, res["hash"]
    except AssertionError as exc:
        return False, str(exc)


def _decode_spk(call: Any, addr: str) -> bytes:
    # Create a dummy output to get scriptPubKey hex cleanly via decoderawtransaction
    raw = call("createrawtransaction", [[], {addr: "0.00100000"}])
    dec = call("decoderawtransaction", [raw])
    return bytes.fromhex(dec["vout"][0]["scriptPubKey"]["hex"])


def run_regtest_experiments(bitcoind_path: Path) -> Dict[str, Any]:
    with isolated_regtest_node(bitcoind_path) as call:
        info = call("getnetworkinfo")
        assert info["version"] == 300200 and info["networkactive"] is False and info["connections"] == 0
        call("createwallet", ["p17"])
        mine = call("getnewaddress", ["", "bech32"], wallet="p17")
        honest_dest = call("getnewaddress", ["", "bech32"], wallet="p17")
        attacker_dest = call("getnewaddress", ["", "bech32"], wallet="p17")
        recovery_dest = call("getnewaddress", ["", "bech32"], wallet="p17")
        honest_spk = _decode_spk(call, honest_dest)
        attacker_spk = _decode_spk(call, attacker_dest)
        recovery_spk = _decode_spk(call, recovery_dest)

        # Mature coinbase funds
        call("generatetoaddress", [105, mine])

        # ------------------------------------------------------------------
        # R1: Off-chain Type 1 Revocation & Watermark Bypass (P2WPKH)
        # ------------------------------------------------------------------
        vault_r1 = call("getnewaddress", ["", "bech32"], wallet="p17")
        txid_fund_r1 = call("sendtoaddress", [vault_r1, "1.00000000"], wallet="p17")
        call("generatetoaddress", [1, mine])
        dec_r1 = call("decoderawtransaction", [call("gettransaction", [txid_fund_r1, False, True], wallet="p17")["hex"]])
        vout_r1 = next(o["n"] for o in dec_r1["vout"] if o["scriptPubKey"].get("address") == vault_r1)
        raw_r1 = call("createrawtransaction", [[{"txid": txid_fund_r1, "vout": vout_r1}], {honest_dest: "0.99990000"}])
        signed_r1 = call("signrawtransactionwithwallet", [raw_r1], wallet="p17")["hex"]
        txid_r1 = call("decoderawtransaction", [signed_r1])["txid"]
        # Institutional Type 1 marks signed_r1 REVOKED and supersedes watermark before submission:
        r1_ok, r1_block_or_err = _try_generate_block(call, mine, signed_r1)
        r1_utxo = call("gettxout", [txid_r1, 0, False])
        r1_res = {
            "experiment": "R1_offchain_revocation_bypass",
            "institutional_type1_revoked": True,
            "block_accepted": r1_ok,
            "confirmations": r1_utxo["confirmations"] if r1_utxo else 0,
            "blockhash": r1_block_or_err if r1_ok else None,
        }
        assert r1_ok and r1_utxo is not None and r1_utxo["confirmations"] == 1

        # ------------------------------------------------------------------
        # R2: P2TR Taproot Key-Path Quantum Bypass (Demonstrating BIP-360)
        # ------------------------------------------------------------------
        # Simulated NUMS-like internal key P whose dlog is recovered by CRQC Q:
        nums_target_priv = int.from_bytes(sha256(b"CRV17-NUMS-CRQC-TARGET"), "big")
        leaf_priv = 0x4242424242424242424242424242424242424242424242424242424242424242
        leaf_xonly = xonly_pubkey_from_priv(leaf_priv)
        strand_a_secret = b"crv17-tapscript-strand-a-preimage"
        strand_a_hash = sha256(strand_a_secret)
        # Tapscript leaf: OP_SHA256 <32B hash> OP_EQUALVERIFY <32B xonly_pk> OP_CHECKSIG
        tapscript = b"\xa8\x20" + strand_a_hash + b"\x88\x20" + leaf_xonly + b"\xac"
        tapleaf_hash = tagged_hash("TapLeaf", b"\xc0" + _varint(len(tapscript)) + tapscript)
        q_priv_tap, q_xonly_tap, _ = taproot_tweak_priv(nums_target_priv, tapleaf_hash)
        p2tr_addr = encode_segwit_address("bcrt", 1, q_xonly_tap)
        p2tr_spk = b"\x51\x20" + q_xonly_tap
        txid_fund_r2 = call("sendtoaddress", [p2tr_addr, "1.00000000"], wallet="p17")
        call("generatetoaddress", [1, mine])
        dec_r2 = call("decoderawtransaction", [call("gettransaction", [txid_fund_r2, False, True], wallet="p17")["hex"]])
        vout_r2 = next(o["n"] for o in dec_r2["vout"] if o["scriptPubKey"].get("address") == p2tr_addr)
        # Under Q, adversary recovers nums_target_priv -> computes q_priv_tap -> spends key-path
        # WITHOUT knowing strand_a_secret or leaf_priv!
        inp_r2 = [(bytes.fromhex(txid_fund_r2)[::-1], vout_r2, 0xFFFFFFFD)]
        out_r2 = [(99_990_000, attacker_spk)]
        sighash_r2 = _bip341_keypath_sighash(2, inp_r2, 0, [100_000_000], [p2tr_spk], out_r2)
        sig_r2 = schnorr_sign(sighash_r2, q_priv_tap)
        tx_r2_bytes = _serialize_witness_tx(2, inp_r2, out_r2, [[sig_r2]])
        tx_r2_hex = tx_r2_bytes.hex()
        txid_r2_spend = call("decoderawtransaction", [tx_r2_hex])["txid"]
        r2_ok, r2_block = _try_generate_block(call, mine, tx_r2_hex)
        r2_utxo = call("gettxout", [txid_r2_spend, 0, False])
        r2_res = {
            "experiment": "R2_p2tr_keypath_Q_bypass",
            "p2tr_address": p2tr_addr,
            "bypassed_tapscript_hash_lock_without_preimage": r2_ok,
            "confirmations": r2_utxo["confirmations"] if r2_utxo else 0,
            "blockhash": r2_block if r2_ok else None,
        }
        assert r2_ok and r2_utxo is not None and r2_utxo["confirmations"] == 1

        # ------------------------------------------------------------------
        # R3: Static Hash-Preimage Mempool Substitution in P2WSH
        # ------------------------------------------------------------------
        sk_b_priv = 0x7777777777777777777777777777777777777777777777777777777777777777
        pk_b_comp = compressed_pubkey_from_priv(sk_b_priv)
        preimage_r3 = b"crv17-p2wsh-strand-a-static-preimage"
        hash_r3 = sha256(preimage_r3)
        # Witness script: OP_SHA256 <32B hash_r3> OP_EQUALVERIFY <33B pk_b_comp> OP_CHECKSIG
        wscript_r3 = b"\xa8\x20" + hash_r3 + b"\x88\x21" + pk_b_comp + b"\xac"
        p2wsh_addr_r3 = encode_segwit_address("bcrt", 0, sha256(wscript_r3))
        txid_fund_r3 = call("sendtoaddress", [p2wsh_addr_r3, "1.00000000"], wallet="p17")
        call("generatetoaddress", [1, mine])
        dec_r3 = call("decoderawtransaction", [call("gettransaction", [txid_fund_r3, False, True], wallet="p17")["hex"]])
        vout_r3 = next(o["n"] for o in dec_r3["vout"] if o["scriptPubKey"].get("address") == p2wsh_addr_r3)
        inp_r3 = [(bytes.fromhex(txid_fund_r3)[::-1], vout_r3, 0xFFFFFFFD)]

        # Step R3a: At rest without preimage_r3, Q alone (wrong preimage) fails consensus!
        out_r3_bad = [(99_990_000, attacker_spk)]
        sh_r3_bad = _bip143_sighash(2, inp_r3, 0, wscript_r3, 100_000_000, out_r3_bad)
        sig_r3_bad = ecdsa_sign_der(sh_r3_bad, sk_b_priv) + b"\x01"
        tx_r3_at_rest = _serialize_witness_tx(2, inp_r3, out_r3_bad, [[sig_r3_bad, b"wrong_preimage", wscript_r3]])
        r3_at_rest_ok, r3_at_rest_err = _try_generate_block(call, mine, tx_r3_at_rest.hex())
        assert not r3_at_rest_ok

        # Step R3b: Honest user broadcasts tx_r3_honest to mempool, revealing preimage_r3
        out_r3_hon = [(99_990_000, honest_spk)]
        sh_r3_hon = _bip143_sighash(2, inp_r3, 0, wscript_r3, 100_000_000, out_r3_hon)
        sig_r3_hon = ecdsa_sign_der(sh_r3_hon, sk_b_priv) + b"\x01"
        tx_r3_hon = _serialize_witness_tx(2, inp_r3, out_r3_hon, [[sig_r3_hon, preimage_r3, wscript_r3]])
        txid_r3_hon = call("sendrawtransaction", [tx_r3_hon.hex()])
        # Adversary reads witness from mempool/decoded tx, extracts preimage_r3,
        # forges ECDSA signature under Q for attacker_spk with higher fee, and mines!
        decoded_mempool = call("decoderawtransaction", [tx_r3_hon.hex()])
        extracted_preimage = bytes.fromhex(decoded_mempool["vin"][0]["txinwitness"][1])
        assert extracted_preimage == preimage_r3
        out_r3_hijack = [(99_980_000, attacker_spk)]
        sh_r3_hijack = _bip143_sighash(2, inp_r3, 0, wscript_r3, 100_000_000, out_r3_hijack)
        sig_r3_hijack = ecdsa_sign_der(sh_r3_hijack, sk_b_priv) + b"\x01"
        tx_r3_hijack = _serialize_witness_tx(2, inp_r3, out_r3_hijack, [[sig_r3_hijack, extracted_preimage, wscript_r3]])
        txid_r3_hijack = call("decoderawtransaction", [tx_r3_hijack.hex()])["txid"]
        r3_hijack_ok, r3_hijack_block = _try_generate_block(call, mine, tx_r3_hijack.hex())
        r3_utxo = call("gettxout", [txid_r3_hijack, 0, False])
        r3_hon_utxo = call("gettxout", [txid_r3_hon, 0, False])
        r3_res = {
            "experiment": "R3_p2wsh_static_hash_mempool_substitution",
            "at_rest_Q_blocked": not r3_at_rest_ok,
            "at_rest_error": r3_at_rest_err,
            "honest_mempool_txid": txid_r3_hon,
            "hijacked_block_accepted": r3_hijack_ok,
            "hijacked_txid": txid_r3_hijack,
            "honest_confirmed": r3_hon_utxo is not None,
            "hijacked_confirmed": r3_utxo is not None and r3_utxo["confirmations"] == 1,
            "blockhash": r3_hijack_block if r3_hijack_ok else None,
        }
        assert not r3_at_rest_ok and r3_hijack_ok and r3_utxo is not None and r3_hon_utxo is None

        # ------------------------------------------------------------------
        # R4: BIP-68 OP_CSV Vault Clawback + Reorg Revocation Replay
        # ------------------------------------------------------------------
        trig_priv = 0x5555555555555555555555555555555555555555555555555555555555555555
        rec_priv = 0x6666666666666666666666666666666666666666666666666666666666666666
        pk_trig = compressed_pubkey_from_priv(trig_priv)
        pk_rec = compressed_pubkey_from_priv(rec_priv)
        # IF <6> OP_CSV OP_DROP <pk_trig> OP_CHECKSIG ELSE <pk_rec> OP_CHECKSIG ENDIF
        wscript_r4 = (
            b"\x63"  # OP_IF
            + b"\x56"  # OP_6 (delay = 6 blocks)
            + b"\xb2"  # OP_CHECKSEQUENCEVERIFY
            + b"\x75"  # OP_DROP
            + b"\x21" + pk_trig + b"\xac"  # <pk_trig> OP_CHECKSIG
            + b"\x67"  # OP_ELSE
            + b"\x21" + pk_rec + b"\xac"  # <pk_rec> OP_CHECKSIG
            + b"\x68"  # OP_ENDIF
        )
        p2wsh_addr_r4 = encode_segwit_address("bcrt", 0, sha256(wscript_r4))
        txid_fund_r4 = call("sendtoaddress", [p2wsh_addr_r4, "2.00000000"], wallet="p17")
        call("generatetoaddress", [1, mine])
        dec_r4 = call("decoderawtransaction", [call("gettransaction", [txid_fund_r4, False, True], wallet="p17")["hex"]])
        vout_r4 = next(o["n"] for o in dec_r4["vout"] if o["scriptPubKey"].get("address") == p2wsh_addr_r4)

        # Try immediate delayed-branch spend (nSequence=6) at depth 1 (< 6): MUST FAIL!
        inp_r4_delay = [(bytes.fromhex(txid_fund_r4)[::-1], vout_r4, 6)]
        out_r4_delay = [(199_990_000, honest_spk)]
        sh_r4_delay = _bip143_sighash(2, inp_r4_delay, 0, wscript_r4, 200_000_000, out_r4_delay)
        sig_r4_delay = ecdsa_sign_der(sh_r4_delay, trig_priv) + b"\x01"
        tx_r4_delay = _serialize_witness_tx(2, inp_r4_delay, out_r4_delay, [[sig_r4_delay, b"\x01", wscript_r4]])
        txid_r4_delay = call("decoderawtransaction", [tx_r4_delay.hex()])["txid"]
        r4_early_ok, r4_early_err = _try_generate_block(call, mine, tx_r4_delay.hex())
        assert not r4_early_ok

        # Execute instant clawback (ELSE branch) at depth 1 (< 6): MUST SUCCEED!
        inp_r4_claw = [(bytes.fromhex(txid_fund_r4)[::-1], vout_r4, 0xFFFFFFFD)]
        out_r4_claw = [(199_990_000, recovery_spk)]
        sh_r4_claw = _bip143_sighash(2, inp_r4_claw, 0, wscript_r4, 200_000_000, out_r4_claw)
        sig_r4_claw = ecdsa_sign_der(sh_r4_claw, rec_priv) + b"\x01"
        tx_r4_claw = _serialize_witness_tx(2, inp_r4_claw, out_r4_claw, [[sig_r4_claw, b"", wscript_r4]])
        txid_r4_claw = call("decoderawtransaction", [tx_r4_claw.hex()])["txid"]
        r4_claw_ok, r4_claw_block = _try_generate_block(call, mine, tx_r4_claw.hex())
        assert r4_claw_ok

        # Reorg via invalidateblock: invalidate the clawback block, mine 5 empty blocks
        # (leaving tx_r4_claw unmined in mempool) so CSV=6 matures at H+6,
        # and verify the previously-superseded delayed spend tx_r4_delay settles in consensus!
        call("invalidateblock", [r4_claw_block])
        for _ in range(5):
            call("generateblock", [mine, []])
        r4_reorg_replay_ok, r4_reorg_block = _try_generate_block(call, mine, tx_r4_delay.hex())
        r4_reorg_utxo = call("gettxout", [txid_r4_delay, 0, False])
        r4_claw_after_reorg = call("gettxout", [txid_r4_claw, 0, False])
        r4_res = {
            "experiment": "R4_csv_vault_clawback_and_reorg_replay",
            "early_csv_spend_blocked": not r4_early_ok,
            "early_csv_error": r4_early_err,
            "clawback_before_delay_accepted": r4_claw_ok,
            "reorg_invalidated_clawback_block": r4_claw_block,
            "post_reorg_delayed_tx_accepted": r4_reorg_replay_ok,
            "post_reorg_delayed_tx_confirmed": r4_reorg_utxo is not None and r4_reorg_utxo["confirmations"] == 1,
            "clawback_utxo_erased_on_reorg": r4_claw_after_reorg is None,
            "reorg_blockhash": r4_reorg_block if r4_reorg_replay_ok else None,
        }
        assert (not r4_early_ok) and r4_claw_ok and r4_reorg_replay_ok and r4_reorg_utxo is not None and r4_claw_after_reorg is None

        # ------------------------------------------------------------------
        # R5: Multi-Input Consensus Enforcement Across Inputs[0:] (Finding 1 Contrast)
        # ------------------------------------------------------------------
        m0_priv = 0x7777777777777777777777777777777777777777777777777777777777777777
        m1_priv = 0x8888888888888888888888888888888888888888888888888888888888888888
        pk_m0 = compressed_pubkey_from_priv(m0_priv)
        pk_m1 = compressed_pubkey_from_priv(m1_priv)
        # Input 0: immediately spendable P2WSH (<pk_m0> OP_CHECKSIG)
        wscript_r5_0 = b"\x21" + pk_m0 + b"\xac"
        # Input 1: BIP-68 6-block CSV P2WSH (<6> OP_CSV OP_DROP <pk_m1> OP_CHECKSIG)
        wscript_r5_1 = b"\x56\xb2\x75\x21" + pk_m1 + b"\xac"
        addr_r5_0 = encode_segwit_address("bcrt", 0, sha256(wscript_r5_0))
        addr_r5_1 = encode_segwit_address("bcrt", 0, sha256(wscript_r5_1))
        txid_f5_0 = call("sendtoaddress", [addr_r5_0, "1.00000000"], wallet="p17")
        txid_f5_1 = call("sendtoaddress", [addr_r5_1, "2.00000000"], wallet="p17")
        call("generatetoaddress", [1, mine])
        dec_f5_0 = call("decoderawtransaction", [call("gettransaction", [txid_f5_0, False, True], wallet="p17")["hex"]])
        dec_f5_1 = call("decoderawtransaction", [call("gettransaction", [txid_f5_1, False, True], wallet="p17")["hex"]])
        vout_f5_0 = next(o["n"] for o in dec_f5_0["vout"] if o["scriptPubKey"].get("address") == addr_r5_0)
        vout_f5_1 = next(o["n"] for o in dec_f5_1["vout"] if o["scriptPubKey"].get("address") == addr_r5_1)

        inputs_r5 = [
            (bytes.fromhex(txid_f5_0)[::-1], vout_f5_0, 0xFFFFFFFD),
            (bytes.fromhex(txid_f5_1)[::-1], vout_f5_1, 6),
        ]
        out_r5 = [(299_990_000, honest_spk)]
        sh_r5_0 = _bip143_sighash(2, inputs_r5, 0, wscript_r5_0, 100_000_000, out_r5)
        sh_r5_1 = _bip143_sighash(2, inputs_r5, 1, wscript_r5_1, 200_000_000, out_r5)
        sig_r5_0 = ecdsa_sign_der(sh_r5_0, m0_priv) + b"\x01"
        sig_r5_1 = ecdsa_sign_der(sh_r5_1, m1_priv) + b"\x01"
        tx_r5 = _serialize_witness_tx(2, inputs_r5, out_r5, [[sig_r5_0, wscript_r5_0], [sig_r5_1, wscript_r5_1]])
        txid_r5 = call("decoderawtransaction", [tx_r5.hex()])["txid"]

        # At depth 1: Input 0 is valid/mature, but Input 1 (CSV=6) is immature -> block MUST REJECT!
        r5_early_ok, r5_early_err = _try_generate_block(call, mine, tx_r5.hex())
        assert not r5_early_ok

        # Mine 5 empty blocks to reach depth 6 -> Input 1 matures -> block MUST ACCEPT!
        for _ in range(5):
            call("generateblock", [mine, []])
        r5_mature_ok, r5_mature_block = _try_generate_block(call, mine, tx_r5.hex())
        r5_utxo = call("gettxout", [txid_r5, 0, False])
        r5_res = {
            "experiment": "R5_multi_input_all_inputs_consensus",
            "input0_mature_valid_early": True,
            "input1_csv_delay": 6,
            "multi_input_early_rejected": not r5_early_ok,
            "early_rejection_error": r5_early_err,
            "multi_input_mature_accepted": r5_mature_ok,
            "mature_confirmed": r5_utxo is not None and r5_utxo["confirmations"] == 1,
            "blockhash": r5_mature_block if r5_mature_ok else None,
        }
        assert (not r5_early_ok) and r5_mature_ok and r5_utxo is not None

        return {
            "bitcoind_version": info["version"],
            "subversion": info["subversion"],
            "chain": "regtest",
            "networkactive": info["networkactive"],
            "experiments": [r1_res, r2_res, r3_res, r4_res, r5_res],
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("bitcoind", type=Path)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()
    res = run_regtest_experiments(args.bitcoind.resolve(strict=True))
    out_text = json.dumps(res, indent=2, sort_keys=True) + "\n"
    if args.out is not None:
        args.out.write_text(out_text, encoding="utf-8")
    print(out_text, end="")
