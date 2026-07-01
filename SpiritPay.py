import os
import hmac
import hashlib
import time
import secrets
from contextlib import asynccontextmanager
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator
from fastapi import FastAPI, HTTPException, status, Depends, Request
from fastapi.middleware.cors import CORSMiddleware

ENV_ZONE = os.getenv("SPIRITPAY_LOCAL_ZONE", "IN")
ENV_SECRET = os.getenv("PRODUCTION_MASTER_SECRET", "SHARED_SECRET_KEY_GAFFAR_7658999876_2026").encode('utf-8')
ENV_ARCHITECT = os.getenv("ARCHITECT_SIGNATURE_AUTHORITY", "Shaik Abdul Gaffar")

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("=" * 80)
    print(f"[BOOT] SPIRITPAY SOVEREIGN ENGINE DEPLOYMENT CORE ONLINE")
    print(f"[BOOT] Authority Context Sign-off : {ENV_ARCHITECT}")
    print(f"[BOOT] Operational Zone Boundary   : {ENV_ZONE}")
    print("=" * 80)
    yield

app = FastAPI(title="SpiritPay Sovereign Engine Gateway", version="2.0.0-PROD", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class PaymentRequest(BaseModel):
    account_id: str = Field(..., pattern=r"^ACC-[0-9]{6}$")
    amount: float = Field(..., gt=0.0)
    currency: str = Field(..., min_length=3, max_length=3)
    payment_rail: str = Field(..., examples=["UPI", "SEPA", "FEDNOW"])
    source_ip: str = Field(..., examples=["103.15.244.1"])

    @field_validator('currency')
    @classmethod
    def normalize_currency_string(cls, v: str) -> str:
        return v.upper()

class OfflineBatchEnvelope(BaseModel):
    canonical_payload: str
    client_signature: str

def verify_perimeter_security_boundaries(request: Request, payload: PaymentRequest):
    malicious_tokens = ["DROP TABLE", "OR 1=1", "UNION SELECT", "--;"]
    if any(token in payload.account_id.upper() for token in malicious_tokens):
        raise HTTPException(status_code=400, detail="Perimeter Shield Exception: Input payload contains illegal injection structures.")
    if ENV_ZONE == "IN" and payload.currency != "INR":
        raise HTTPException(status_code=403, detail=f"Sovereignty Domain Mismatch: This edge partition is pinned to currency code limits for zone {ENV_ZONE}.")
    return True

@app.post("/api/v1/charge", status_code=status.HTTP_202_ACCEPTED)
async def execute_charge(payload: PaymentRequest, verified: bool = Depends(verify_perimeter_security_boundaries)):
    tx_id = f"SPTX_{secrets.token_hex(8).upper()}"
    timestamp = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    sig_base = f"{tx_id}|{payload.amount}|{timestamp}"
    server_signature = hmac.new(ENV_SECRET, sig_base.encode('utf-8'), hashlib.sha256).hexdigest()
    return {
        "transaction_id": tx_id,
        "status": "SETTLED_IMMEDIATE" if payload.payment_rail in ["UPI", "SEPA"] else "PENDING_SETTLEMENT",
        "settlement_rail": payload.payment_rail,
        "cleared_at": timestamp,
        "cryptographic_anchor": server_signature,
        "node_signature_authority": ENV_ARCHITECT
    }

@app.post("/api/v1/saf/sync")
async def reconcile_offline_batch(batch: List[OfflineBatchEnvelope]):
    processed_count = 0
    for item in batch:
        computed_hash = hmac.new(ENV_SECRET, item.canonical_payload.encode('utf-8'), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(computed_hash, item.client_signature):
            raise HTTPException(status_code=401, detail="Asynchronous Verification Failure: Signed signature sequence matrix mismatch.")
        processed_count += 1
    return {"status": "SUCCESS", "synced_records": processed_count, "audited_by": ENV_ARCHITECT}

@app.get("/healthz")
async def system_health_ping():
    return {"status": "HEALTHY", "engine_version": "2.0.0-PROD", "orchestration_authority": ENV_ARCHITECT}