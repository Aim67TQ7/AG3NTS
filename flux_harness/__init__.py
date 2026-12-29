"""One shared lifecycle harness. Agent packages supply only bounded job logic."""

from .bindings import BoundRunner
from .runtime import Context, Harness, Result, run_job
