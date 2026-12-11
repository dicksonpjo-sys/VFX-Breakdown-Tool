"""Speed paths for the breakdown part: GPU probe and faster encoder choice (v0.5, checkpoint 2).

Placeholder committed first so `media.encoder_args(fast=True)` already works: it returns the
arguments unchanged until the real choice is added.
"""
from __future__ import annotations


def fast_encoder_args(ref, base_args: list[str]) -> list[str]:
    return base_args
