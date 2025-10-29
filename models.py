# models.py

from uagents import Model

class JobRequest(Model):
    """A client broadcasts this to find a worker."""
    required_skill: str  # e.g., "Python"

class Bid(Model):
    """A worker sends this back to the client."""
    worker_name: str
    worker_address: str
    price: float
    metta_proof: str      # The "brain" proof: "(Skill 'alice' 'Python') is True"
    onchain_credential: str # The "truth" proof: "https://solscan.io/token/..."

class ChatMessage(Model):
    """Chat message for ASI:One integration."""
    message: str
