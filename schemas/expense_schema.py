from pydantic import BaseModel, Field, ConfigDict, field_validator


class LineItem(BaseModel):
    model_config = ConfigDict(extra="ignore")
    description: str
    quantity: float = 1
    unit_price: float | None = None
    amount: float


class ExpenseRecord(BaseModel):
    model_config = ConfigDict(extra="ignore")

    receipt_id: str
    transaction_date: str
    vendor_name: str
    category: str = "Uncategorized"
    line_items: list[LineItem] = Field(default_factory=list)
    currency: str
    subtotal_local: float
    tax_local: float = 0.0
    tip_local: float = 0.0
    total_local: float
    exchange_rate_to_usd: float
    total_usd: float
    payment_method: str = "Unknown"
    ocr_confidence: float = 0.95
    audit_status: str = "Pending review"
    audit_flags: list[str] = Field(default_factory=list)
    audit_findings: list[dict] = Field(default_factory=list)
    audit_checks: list[dict] = Field(default_factory=list)
    recommended_action: str = "Pending audit"
    source: str = "receipt_upload"

    @field_validator("tax_local", "tip_local", mode="before")
    @classmethod
    def missing_optional_amounts_are_zero(cls, value):
        return 0.0 if value is None or value == "" else value
