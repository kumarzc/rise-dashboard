"""Backwards-compatible shim: the engine now lives in rise.agents.recommender."""
from .agents.recommender import RecommendationEngine, playbook, FIX_TYPES  # noqa: F401
