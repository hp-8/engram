"""Typed memory records.

These are passed to Graphiti as custom edge types, so extraction pulls out
decisions, learnings and preferences rather than generic summaries.
"""

from pydantic import BaseModel, Field


class Decision(BaseModel):
    """A choice made in a project, with its reason and the options rejected."""

    reason: str | None = Field(None, description="Why this option was chosen")
    rejected: str | None = Field(None, description="Alternatives that were considered and rejected")


class Learning(BaseModel):
    """Something discovered that should change future behavior, e.g. a library quirk."""

    evidence: str | None = Field(None, description="What showed this to be true")


class Preference(BaseModel):
    """A standing rule or taste that applies across projects."""

    scope: str | None = Field(None, description="Where the preference applies")


EDGE_TYPES: dict[str, type[BaseModel]] = {
    "Decision": Decision,
    "Learning": Learning,
    "Preference": Preference,
}

EXTRACTION_INSTRUCTIONS = """\
Extract only durable engineering knowledge: decisions (with reason and rejected options),
learnings that should change future behavior, and standing preferences.
Ignore progress narration, file edits, transient errors that were fixed, and small talk.
It is correct to extract nothing when the session contains nothing durable.
"""
