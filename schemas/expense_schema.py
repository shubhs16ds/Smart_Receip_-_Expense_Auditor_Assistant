from pydantic import BaseModel, Field, ConfigDict
class LineItem(BaseModel):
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
    tax_local: float = 0
    tip_local: float = 0
    total_local: float
    exchange_rate_to_usd: float
    total_usd: float
    payment_method: str = "Unknown"
    ocr_confidence: float = 0.95
    audit_status: str = "Pending review"
    audit_flags: list[str] = Field(default_factory=list)
    source: str = "receipt_upload"
