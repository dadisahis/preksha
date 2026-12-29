"""Personalized proposals contain supported inputs, never invented financial results."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field
from app.categories import SpendingCategory
from app.schemas.look_back import LookBackRequest
from app.visualizations.registry import ComponentType


class RecommendationContext(BaseModel):
    reference_date: date
    language: str = Field(default="en-IN", pattern=r"^(en|hi|bn|gu|kn|ml|mr|od|pa|ta|te)-IN$")
    script_style: Literal["native", "romanized"] = "native"


class LookAheadCandidate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kind: Literal["income_delay", "purchase_postponement", "subscription_pause",
                  "spending_reduction", "cash_buffer"]
    horizon_days: int = Field(strict=True, ge=30, le=60)
    reduction_percentage: int | None = Field(default=None, strict=True, ge=10, le=50)
    rationale: str = Field(min_length=1, max_length=280)


class LookAheadCandidateSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidates: list[LookAheadCandidate] = Field(max_length=3)


class LookAheadRecommendation(BaseModel):
    key: str
    kind: Literal["income_delay", "purchase_postponement", "subscription_pause",
                  "spending_reduction", "cash_buffer"]
    title: str
    rationale: str
    account_id: UUID
    horizon_days: int = Field(strict=True, ge=30, le=60)
    reduction_percentage: int | None = None


class LookAheadRecommendations(BaseModel):
    user_id: UUID
    reference_date: date
    source: Literal["model", "fallback", "no_data"]
    items: list[LookAheadRecommendation]


class Candidate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    category: SpendingCategory
    percentage: int = Field(strict=True, ge=10, le=50)
    rationale: str = Field(min_length=1, max_length=280)


class CandidateSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    candidates: list[Candidate] = Field(max_length=3)


class Recommendation(BaseModel):
    key: str
    title: str
    rationale: str
    request: LookBackRequest
    observed_net_paise: int
    purchase_count: int


class Recommendations(BaseModel):
    user_id: UUID
    reference_date: date
    start_date: date
    end_date: date
    source: Literal["model", "fallback", "no_data"]
    items: list[Recommendation]


class PresentationChoice(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: ComponentType
    metric_ref: str | None = None
    dataset_ref: str | None = None


class PresentationSelection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    components: list[PresentationChoice] = Field(max_length=8)


class RevisionRequest(BaseModel):
    expected_revision: int = Field(strict=True, ge=1)



class SpeechRequest(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    language: str = Field(default="en-IN", pattern=r"^(en|hi|bn|gu|kn|ml|mr|od|pa|ta|te)-IN$")
