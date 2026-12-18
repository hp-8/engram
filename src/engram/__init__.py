"""engram: engineering memory with intelligent forgetting, built on Graphiti."""

import os

# Privacy first: Graphiti phones home by default. Off unless the user opts in.
os.environ.setdefault("GRAPHITI_TELEMETRY_ENABLED", "false")

__version__ = "0.1.0"
