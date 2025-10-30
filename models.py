# models.py

from pydantic import BaseModel


class JobRequest(BaseModel):
    title: str
    required_skill: str


class Bid(BaseModel):
    worker_address: str
    price: float
    metta_proof: str
    onchain_credential: str
