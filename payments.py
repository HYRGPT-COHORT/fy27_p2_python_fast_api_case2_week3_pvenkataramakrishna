from uuid import uuid4
 
from fastapi import FastAPI
from pydantic import BaseModel, Field
 
app = FastAPI(title="Mock Payment Service")
 
 
class ChargeRequest(BaseModel):
    amount: int = Field(gt=0)
    currency: str = "INR"
    token: str
 
 
@app.post("/charge")
async def charge_payment(request: ChargeRequest):
    if request.token == "tok_declined":
        return {
            "status": "declined",
            "transaction_id": None,
            "message": "Payment was declined",
        }
 
    return {
        "status": "approved",
        "transaction_id": str(uuid4()),
        "amount": request.amount,
        "currency": request.currency,
        "message": "Payment approved",
    }
 