from pydantic import BaseModel


class PaymentInitiate(BaseModel):
    plan: str
    provider: str


class PaymentStatus(BaseModel):
    status: str
    payment_id: int
