"""Retrospective category reductions. All amounts are integer paise."""
from datetime import date
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator, model_validator
from app.categories import SpendingCategory

from app.schemas.visualization import ExecutionResult, ComponentSelection
from app.schemas.simulation import Contract, NonnegativePaise, Paise, SimulationResult


class LookBackRequest(Contract):
    """Choose which spending to reduce and optionally replay one account day by day."""

    category: SpendingCategory = Field(
        description="Expense tag to reduce. Other categories keep their recorded amounts.",
    )
    percentage: int = Field(
        strict=True, ge=1, le=100,
        description="Whole percentage to cut from each account's net category spending, capped at eligible purchases. Use 30 for 30%.",
    )
    merchant: str | None = Field(default=None, min_length=1, max_length=120,
                                 description="Optional exact merchant name within the selected category.")
    start_date: date = Field(
        description="First day included in the comparison. Cash replay uses the previous day's closing balance.",
    )
    end_date: date = Field(
        description="Last day included. The historical period can cover up to 366 days, including both endpoints.",
    )
    account_ids: tuple[UUID, ...] = Field(
        min_length=1,
        description="Distinct IDs of the user's INR bank, cash or credit card accounts to include in spending totals.",
    )
    replay_account_id: UUID | None = Field(
        default=None,
        description="One bank or cash account from account_ids for daily balances and funding gaps. Omit or set to null for spending totals only.",
    )

    @field_validator("merchant")
    @classmethod
    def clean_merchant(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Merchant name cannot be blank")
        return value.strip() if value is not None else None

    @model_validator(mode="after")
    def validate_scope(self):
        if not 0 <= (self.end_date - self.start_date).days < 366:
            raise ValueError("Select 1 to 366 inclusive days")
        if len(set(self.account_ids)) != len(self.account_ids):
            raise ValueError("Choose each account once")
        if self.replay_account_id and self.replay_account_id not in self.account_ids:
            raise ValueError("Replay account must be in scope")
        return self


class ObservedEntry(Contract):
    """One unchanged transaction from the historical ledger."""

    id: UUID = Field(
        description="Original ledger entry ID used to trace a hypothetical change back to its source.",
    )
    account_id: UUID = Field(
        description="Account whose balance changed when this entry was recorded.",
    )
    occurred_on: date = Field(
        description="Day the transaction affected the account balance.",
    )
    kind: Literal["expense", "income", "transfer", "adjustment"] = Field(
        description="Type of movement. Only expense entries count toward category spending.",
    )
    category: str | None = Field(
        description="Original transaction tag, or null for an untagged entry.",
    )
    merchant: str | None = None
    amount_paise: Paise = Field(
        description="Signed balance change in paise. Purchases are negative and expense refunds are positive.",
    )
    protected: bool = Field(
        default=False,
        description="True when a linked commitment is essential or disallows reduction. Its purchase stays unchanged.",
    )

    @field_validator("amount_paise")
    @classmethod
    def nonzero(cls, value: int) -> int:
        if value == 0:
            raise ValueError("Observed movements must be nonzero")
        return value


class PurchaseChange(Contract):
    """A proposed edit to one purchase. Both amounts are unsigned costs in paise."""

    entry_id: UUID = Field(
        description="ID of the original purchase in the ledger.",
    )
    occurred_on: date = Field(
        description="Original purchase date, which stays the same in this scenario.",
    )
    original_paise: NonnegativePaise = Field(
        description="Amount actually paid before applying the reduction.",
    )
    hypothetical_paise: NonnegativePaise = Field(
        description="Amount the purchase would have cost after its share of the reduction. Zero means fully avoided.",
    )


class AccountImpact(Contract):
    """Spending comparison for the selected category on one account."""

    account_id: UUID = Field(
        description="Selected account these totals and purchase changes belong to.",
    )
    purchases_paise: NonnegativePaise = Field(
        description="Total purchase cost in paise before refunds, including protected purchases.",
    )
    refunds_paise: NonnegativePaise = Field(
        description="Total refunds credited during the period in paise. These stay unchanged in the scenario.",
    )
    protected_paise: NonnegativePaise = Field(
        description="Portion of purchases_paise excluded from edits because of protected commitments.",
    )
    actual_net_paise: Paise = Field(
        description="Recorded purchases less refunds in paise. Can be negative when refunds exceed purchases.",
    )
    hypothetical_net_paise: Paise = Field(
        description="Spending in paise after reducing eligible purchases and subtracting the same refunds.",
    )
    reduction_paise: NonnegativePaise = Field(
        description="Actual reduction in paise after rounding and protecting commitments.",
    )
    changes: tuple[PurchaseChange, ...] = Field(
        description="Only purchases whose amounts changed, ordered by transaction date and entry ID.",
    )


class LookBackResult(Contract):
    """Category spending across all selected accounts and an optional single-account cash replay."""

    request: LookBackRequest = Field(
        description="Validated assumptions and account selection used for this comparison.",
    )
    accounts: tuple[AccountImpact, ...] = Field(
        description="Per-account totals and purchase changes, in the order of request.account_ids.",
    )
    actual_net_paise: Paise = Field(
        description="Recorded category spending after refunds across all selected accounts, in paise.",
    )
    hypothetical_net_paise: Paise = Field(
        description="Combined category spending after the hypothetical changes and unchanged refunds, in paise.",
    )
    reduction_paise: NonnegativePaise = Field(
        description="Total expense reduction in paise. Credit card reductions may not increase available cash immediately.",
    )
    replay: SimulationResult | None = Field(
        description="Daily baseline and scenario balances and funding gaps for replay_account_id only. Null when omitted or unavailable.",
    )
    notes: tuple[str, ...] = Field(
        description="Assumptions and data limitations, including reasons a requested cash replay was withheld.",
    )



class ScenarioPresentation(Contract):
    execution: ExecutionResult
    components: tuple[ComponentSelection, ...]
    source: Literal["calculated", "model", "fallback"] = "calculated"


class SimulationArtifact(Contract):
    """Immutable executed result for restoring an Explore workspace."""
    id: UUID = Field(description="Server result ID used to reopen the temporary scenario.")
    type: Literal["look_back"] = "look_back"
    user_id: UUID = Field(description="Owner of the scenario.")
    revision: int = Field(default=1, ge=1, description="Version of this immutable executed snapshot.")
    reference_date: date
    result: LookBackResult
    presentation: ScenarioPresentation | None = None



class ScenarioRun(Contract):
    request: LookBackRequest
    scenario_id: UUID | None = None
    expected_revision: int | None = Field(default=None, strict=True, ge=1)

    @model_validator(mode="after")
    def revision_pair(self):
        if (self.scenario_id is None) != (self.expected_revision is None):
            raise ValueError("Scenario ID and expected revision must be supplied together")
        return self
