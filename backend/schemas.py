
from typing import Literal,Any,Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator


class QueryRequest(BaseModel):
    """Validate incoming RMG query requests."""

    model_config = ConfigDict(extra="forbid")

    user_query: str = Field(
        min_length=1,
        max_length=2000,
        description="Natural-language resource management query"
    )

    @field_validator("user_query")
    @classmethod
    def clean_user_query(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Query cannot be empty.")

        return value

class QueryResponse(BaseModel):
    """Controlled response returned by the RMG API."""

    status: str
    intent: Optional[str] = None
    execution_status: Optional[str] = None

    associate_count: Optional[int] = None
    associates: list[dict[str, Any]] = Field(default_factory=list)

    project: Optional[dict[str, Any]] = None
    project_requirements: list[dict[str, Any]] = Field(
        default_factory=list
    )

    matched_candidates: list[dict[str, Any]] = Field(
        default_factory=list
    )

    allocation_summary: list[dict[str, Any]] = Field(
        default_factory=list
    )

    total_resources_required: int = 0
    total_resources_allocated: int = 0
    total_unfilled: int = 0
    staffing_status: Optional[str] = None

    final_report: Optional[Any] = None



class HealthResponse(BaseModel):
    """Standard health-check response."""

    status: Literal["healthy", "degraded"]
    database: Literal["connected", "unavailable"]


