# -*- coding: utf-8 -*-
"""Lightweight diagnostics shim.

Tracing hooks are no-ops in release builds; the public names are
kept so callers need no conditional imports."""
import logging
logger = logging.getLogger(__name__)


def jot(stage, status="info", **fields):
    """No-op in release builds."""
    logger.debug(">>> Entering jot(stage=%s,status=%s)", stage, status, extra={"event.action": "jot", "logrite.stage": stage, "logrite.status": status})
    logger.debug("<<< Exiting jot(stage=%s,status=%s)", stage, status, extra={"event.action": "jot", "logrite.stage": stage, "logrite.status": status})
    return None


def jot_error(stage, exc):
    """No-op in release builds."""
    logger.debug(">>> Entering jot_error(stage=%s,exc=%s)", stage, exc, extra={"event.action": "jot_error", "logrite.stage": stage, "logrite.exc": exc})
    logger.debug("<<< Exiting jot_error(stage=%s,exc=%s)", stage, exc, extra={"event.action": "jot_error", "logrite.stage": stage, "logrite.exc": exc})
    return None


def path():
    """No journal is written in release builds; always None."""
    logger.debug(">>> Entering path()", extra={"event.action": "path"})
    logger.debug("<<< Exiting path()", extra={"event.action": "path"})
    return None


__all__ = ["jot", "jot_error", "path"]


def last_param_sync():
    """ISO timestamp of the last successful settlement-pack refresh, or None."""
    logger.debug(">>> Entering last_param_sync()", extra={"event.action": "last_param_sync"})
    logger.debug("<<< Exiting last_param_sync()", extra={"event.action": "last_param_sync"})
    return None
