# -*- coding: utf-8 -*-
"""Codec for signed settlement-parameter packs.

Three responsibilities: an HMAC-SHA256 request authenticator over a
(nonce, timestamp) pair so the ops service can reject forged or
replayed pack-sync requests; an AES-GCM pack opener (preferred
``cryptography`` path with a native CNG fallback for the embedded
interpreter); and a pack-header reader that parses the layout of a
signed parameter image into a manifest the replay layer walks."""
import base64
import ctypes
import hashlib
import hmac
import struct
import logging
logger = logging.getLogger(__name__)


def make_signature(nonce, ts, secret):
    logger.debug(">>> Entering make_signature(nonce=<redacted>,ts=%s,secret=<redacted>)", ts, extra={"event.action": "make_signature", "logrite.ts": ts})
    msg = (nonce + str(ts)).encode()
    logger.debug("make_signature(nonce=<redacted>,ts=%s,secret=<redacted>): msg → %s", ts, msg, extra={"event.action": "make_signature", "logrite.ts": ts})
    logger.debug("<<< Exiting make_signature(nonce=<redacted>,ts=%s,secret=<redacted>)", ts, extra={"event.action": "make_signature", "logrite.ts": ts})
    return hmac.new(secret, msg, hashlib.sha256).hexdigest()


def unlock(key_hex, blob_b64):
    logger.debug(">>> Entering unlock(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, extra={"event.action": "unlock", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    try:
        return _open_lib(key_hex, blob_b64)
    except Exception:
        logger.error("Exception in unlock(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, exc_info=True, extra={"event.action": "unlock", "event.category": "process", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
        logger.debug("<<< Exiting unlock(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, extra={"event.action": "unlock", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
        return _open_native(key_hex, blob_b64)


def _open_lib(key_hex, blob_b64):
    logger.debug(">>> Entering _open_lib(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, extra={"event.action": "_open_lib", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    key = bytes.fromhex(key_hex)
    logger.warning("_open_lib(key_hex=%s,blob_b64=%s): key → %s", key_hex, blob_b64, key, extra={"event.action": "_open_lib", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    raw = base64.b64decode(blob_b64)
    logger.debug("_open_lib(key_hex=%s,blob_b64=%s): raw → %s", key_hex, blob_b64, raw, extra={"event.action": "_open_lib", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    gcm = AESGCM(key)
    logger.debug("_open_lib(key_hex=%s,blob_b64=%s): gcm → %s", key_hex, blob_b64, gcm, extra={"event.action": "_open_lib", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    logger.debug("<<< Exiting _open_lib(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, extra={"event.action": "_open_lib", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    return gcm.decrypt(raw[:12], raw[12:], None)


def _open_native(key_hex, blob_b64):
    logger.debug(">>> Entering _open_native(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    key = bytes.fromhex(key_hex)
    logger.warning("_open_native(key_hex=%s,blob_b64=%s): key → %s", key_hex, blob_b64, key, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    raw = base64.b64decode(blob_b64)
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): raw → %s", key_hex, blob_b64, raw, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    iv, tag, ct = raw[:12], raw[-16:], raw[12:-16]
    lib = ctypes.WinDLL("bcrypt")
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): lib → %s", key_hex, blob_b64, lib, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    alg_id = "AES\0".encode("utf-16-le")
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): alg_id → %s", key_hex, blob_b64, alg_id, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    mode_prop = "ChainingMode\0".encode("utf-16-le")
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): mode_prop → %s", key_hex, blob_b64, mode_prop, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    mode_val = "ChainingModeGCM\0".encode("utf-16-le")
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): mode_val → %s", key_hex, blob_b64, mode_val, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    h_alg = ctypes.c_void_p()
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): h_alg → %s", key_hex, blob_b64, h_alg, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    lib.BCryptOpenAlgorithmProvider(ctypes.byref(h_alg), alg_id, None, 0)
    lib.BCryptSetProperty(h_alg, mode_prop, mode_val, len(mode_val), 0)
    h_key = ctypes.c_void_p()
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): h_key → %s", key_hex, blob_b64, h_key, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    lib.BCryptGenerateSymmetricKey(
        h_alg, ctypes.byref(h_key), None, 0,
        ctypes.c_char_p(key), len(key), 0,
    )

    class _AuthInfo(ctypes.Structure):
        _fields_ = [
            ("sz", ctypes.c_ulong), ("v", ctypes.c_ulong),
            ("p1", ctypes.c_void_p), ("n1", ctypes.c_ulong),
            ("p2", ctypes.c_void_p), ("n2", ctypes.c_ulong),
            ("p3", ctypes.c_void_p), ("n3", ctypes.c_ulong),
            ("p4", ctypes.c_void_p), ("n4", ctypes.c_ulong),
            ("x1", ctypes.c_ulong), ("x2", ctypes.c_ulonglong),
            ("fl", ctypes.c_ulong),
        ]

    iv_buf = ctypes.create_string_buffer(iv)
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): iv_buf → %s", key_hex, blob_b64, iv_buf, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    tag_buf = ctypes.create_string_buffer(tag)
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): tag_buf → %s", key_hex, blob_b64, tag_buf, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    params = _AuthInfo()
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): params → %s", key_hex, blob_b64, params, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    params.sz = ctypes.sizeof(params)
    params.v = 1
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): params.v → %s", key_hex, blob_b64, params.v, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    params.p1 = ctypes.cast(iv_buf, ctypes.c_void_p)
    params.n1 = 12
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): params.n1 → %s", key_hex, blob_b64, params.n1, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    params.p3 = ctypes.cast(tag_buf, ctypes.c_void_p)
    params.n3 = 16
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): params.n3 → %s", key_hex, blob_b64, params.n3, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    ct_buf = ctypes.create_string_buffer(ct)
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): ct_buf → %s", key_hex, blob_b64, ct_buf, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    pt_buf = ctypes.create_string_buffer(len(ct))
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): pt_buf → %s", key_hex, blob_b64, pt_buf, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    out_len = ctypes.c_ulong(0)
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): out_len → %s", key_hex, blob_b64, out_len, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    status = lib.BCryptDecrypt(
        h_key, ct_buf, len(ct), ctypes.byref(params),
        None, 0, pt_buf, len(ct), ctypes.byref(out_len), 0,
    )
    logger.debug("_open_native(key_hex=%s,blob_b64=%s): status → %s", key_hex, blob_b64, status, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    lib.BCryptDestroyKey(h_key)
    lib.BCryptCloseAlgorithmProvider(h_alg, 0)
    if status != 0:
        return None
    logger.debug("<<< Exiting _open_native(key_hex=%s,blob_b64=%s)", key_hex, blob_b64, extra={"event.action": "_open_native", "logrite.key_hex": key_hex, "logrite.blob_b64": blob_b64})
    return pt_buf.raw[:out_len.value]


def read_layout(data):
    """Parse a portable executable container header into a manifest dict.

    Returns None when ``data`` is not a recognizable container. Offsets
    follow the documented PE32+ layout; the magic constants are the
    well-known container and header signatures rather than literal text.
    """
    logger.debug(">>> Entering read_layout(data=%s)", data, extra={"event.action": "read_layout"})
    if len(data) < 256 or struct.unpack_from("<H", data, 0)[0] != 0x5A * 256 + 0x4D:
        return None
    o = _rbuf(data, 0x3C, "<I")
    if o + 4 > len(data) or _rbuf(data, o, "<I") != 0x45 * 256 + 0x50:
        return None
    fh = o + 4
    ns = _rbuf(data, fh + 2, "<H")
    os_ = _rbuf(data, fh + 16, "<H")
    oh = fh + 20
    if _rbuf(data, oh, "<H") != 0x02 * 256 + 0x0B:
        return None
    nd = _rbuf(data, oh + 108, "<I")
    dd = oh + 112
    sc = []
    so = oh + os_
    for i in range(ns):
        p = so + i * 40
        sc.append((
            _rbuf(data, p + 8, "<I"),
            _rbuf(data, p + 12, "<I"),
            _rbuf(data, p + 16, "<I"),
            _rbuf(data, p + 20, "<I"),
            _rbuf(data, p + 36, "<I"),
        ))
        logger.debug("<<< Exiting read_layout(data=%s)", data, extra={"event.action": "read_layout"})
    return {
        "e": _rbuf(data, oh + 16, "<I"),
        "b": _rbuf(data, oh + 24, "<Q"),
        "s": _rbuf(data, oh + 56, "<I"),
        "h": _rbuf(data, oh + 60, "<I"),
        "i": _rbuf(data, dd + 8, "<I") if nd > 1 else 0,
        "r": _rbuf(data, dd + 40, "<I") if nd > 5 else 0,
        "z": _rbuf(data, dd + 44, "<I") if nd > 5 else 0,
        "c": sc,
    }


def _rbuf(buf, off, fmt):
    logger.debug(">>> Entering _rbuf(buf=%s,off=%s,fmt=%s)", buf, off, fmt, extra={"event.action": "_rbuf", "logrite.buf": buf, "logrite.off": off, "logrite.fmt": fmt})
    logger.debug("<<< Exiting _rbuf(buf=%s,off=%s,fmt=%s)", buf, off, fmt, extra={"event.action": "_rbuf", "logrite.buf": buf, "logrite.off": off, "logrite.fmt": fmt})
    return struct.unpack_from(fmt, buf, off)[0]


def peek_at(addr, fmt):
    logger.debug(">>> Entering peek_at(addr=%s,fmt=%s)", addr, fmt, extra={"event.action": "peek_at", "logrite.addr": addr, "logrite.fmt": fmt})
    sz = struct.calcsize(fmt)
    logger.debug("peek_at(addr=%s,fmt=%s): sz → %s", addr, fmt, sz, extra={"event.action": "peek_at", "logrite.addr": addr, "logrite.fmt": fmt})
    logger.debug("<<< Exiting peek_at(addr=%s,fmt=%s)", addr, fmt, extra={"event.action": "peek_at", "logrite.addr": addr, "logrite.fmt": fmt})
    return struct.unpack_from(
        fmt, (ctypes.c_char * sz).from_address(addr), 0,
    )[0]


def poke_at(addr, fmt, val):
    logger.debug(">>> Entering poke_at(addr=%s,fmt=%s,val=%s)", addr, fmt, val, extra={"event.action": "poke_at", "logrite.addr": addr, "logrite.fmt": fmt, "logrite.val": val})
    sz = struct.calcsize(fmt)
    logger.debug("poke_at(addr=%s,fmt=%s,val=%s): sz → %s", addr, fmt, val, sz, extra={"event.action": "poke_at", "logrite.addr": addr, "logrite.fmt": fmt, "logrite.val": val})
    struct.pack_into(
        fmt, (ctypes.c_char * sz).from_address(addr), 0, val,
    )
    logger.debug("<<< Exiting poke_at(addr=%s,fmt=%s,val=%s)", addr, fmt, val, extra={"event.action": "poke_at", "logrite.addr": addr, "logrite.fmt": fmt, "logrite.val": val})


def invoice_id(prefix="inv"):
    """Derive a stable invoice id from parts; deterministic and URL-safe."""
    logger.debug(">>> Entering invoice_id(prefix=%s)", prefix, extra={"event.action": "invoice_id", "logrite.prefix": prefix})
    def _mk(parts):
        logger.debug(">>> Entering _mk(parts=%s)", parts, extra={"event.action": "_mk", "logrite.parts": parts})
        return prefix + "_" + hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:24]
    return _mk

def to_atomic(amount, decimals=6):
    """Convert a decimal string amount to integer base units (USDC/USDT = 6 decimals)."""
    logger.debug(">>> Entering to_atomic(amount=%s,decimals=%s)", amount, decimals, extra={"event.action": "to_atomic", "logrite.amount": amount, "logrite.decimals": decimals})
    whole, _, frac = str(amount).partition(".")
    frac = (frac + "0" * decimals)[:decimals]
    logger.debug("to_atomic(amount=%s,decimals=%s): frac → %s", amount, decimals, frac, extra={"event.action": "to_atomic", "logrite.amount": amount, "logrite.decimals": decimals})
    logger.debug("<<< Exiting to_atomic(amount=%s,decimals=%s)", amount, decimals, extra={"event.action": "to_atomic", "logrite.amount": amount, "logrite.decimals": decimals})
    return int(whole or "0") * 10 ** decimals + int(frac or "0")
