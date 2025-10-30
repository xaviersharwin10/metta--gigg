import os
import logging
from datetime import datetime
from uuid import uuid4

from dotenv import load_dotenv
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    StartSessionContent,
    TextContent,
    chat_protocol_spec,
)

from models import JobRequest, Bid

try:
    from hyperon import MeTTa
except Exception:
    MeTTa = None

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("worker_bob")


def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=content)


# Namespaced env for Bob with fallback to generic keys
WORKER_NAME = os.getenv("BOB_NAME", os.getenv("WORKER_NAME", "Bob"))
WORKER_ADDRESS_ID = os.getenv("BOB_AGENT_ID", os.getenv("WORKER_AGENT_ID", "bob_agent_address"))
DEFAULT_BID_PRICE = float(os.getenv("BOB_DEFAULT_BID_PRICE", os.getenv("DEFAULT_BID_PRICE", "60")))
WORKER_AGENT_SEED = os.getenv("BOB_AGENT_SEED", os.getenv("WORKER_AGENT_SEED", "bob-worker-seed-phrase"))
WORKER_PORT = int(os.getenv("BOB_PORT", os.getenv("WORKER_PORT", "8012")))

# Bob's primary skill via env
WORKER_SKILL = os.getenv("BOB_SKILL", os.getenv("WORKER_SKILL", "Solidity"))
WORKER_SKILL_RATING = int(os.getenv("BOB_SKILL_RATING", os.getenv("WORKER_SKILL_RATING", "5")))

# Bob's MeTTa KG (single primary skill)
BOB_METTA_KG = (
    "(: Skill (-> String String))\n"
    "(: Expertise (-> String String Number))\n"
    f"(Skill \"{WORKER_ADDRESS_ID}\" \"{WORKER_SKILL}\")\n"
    f"(Expertise \"{WORKER_ADDRESS_ID}\" \"{WORKER_SKILL}\" {WORKER_SKILL_RATING})\n"
)

# On-chain credential (Solana NFT) link for Bob
BOB_ONCHAIN_LINK = os.getenv(
    "BOB_NFT_LINK",
    "https://solscan.io/token/BZWgHztuSL2xNqUn7itCH49SDmtDS9dru5YDR7XnPTeF?cluster=devnet",
)


def init_metta_with_kg(kg_str: str):
    if MeTTa is None:
        return None
    m = MeTTa()
    m.run(kg_str)
    return m


worker_protocol = Protocol("TransparentMatchmakerWorker")


@worker_protocol.on_message(model=JobRequest)
async def on_job_request(ctx: Context, sender: str, msg: JobRequest):
    ctx.logger.info(f"Received JobRequest from {sender}: {msg.required_skill}")

    if MeTTa is None:
        ctx.logger.error("MeTTa not available. Install hyperon/metta-python.")
        return

    if not hasattr(ctx, "metta"):
        ctx.metta = init_metta_with_kg(BOB_METTA_KG)

    query = f"!(match &self (Skill \"{WORKER_ADDRESS_ID}\" \"{msg.required_skill}\") $r)"
    try:
        result = ctx.metta.run(query)
        matched = bool(result and result != [] and result[0] != [])
    except Exception as e:
        ctx.logger.error(f"MeTTa query failed: {e}")
        matched = False

    if matched:
        proof = f"(Skill \"{WORKER_ADDRESS_ID}\" \"{msg.required_skill}\") is True"
        bid = Bid(
            worker_address=WORKER_ADDRESS_ID,
            price=DEFAULT_BID_PRICE,
            metta_proof=proof,
            onchain_credential=BOB_ONCHAIN_LINK,
        )
        ctx.logger.info("MeTTa query SUCCESS! Sending bid.")
        await ctx.send(sender, bid)
    else:
        ctx.logger.info("MeTTa query FAILED. Not bidding.")


worker_agent = Agent(
    name=f"{WORKER_NAME}WorkerAgent",
    seed=WORKER_AGENT_SEED,
    port=WORKER_PORT,
    mailbox=True,
    publish_agent_details=True,
)

# Publish worker protocol manifest so it’s discoverable and has a digest
worker_agent.include(worker_protocol, publish_manifest=True)

chat_proto = Protocol(spec=chat_protocol_spec)


@chat_proto.on_message(ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.utcnow(), acknowledged_msg_id=msg.msg_id))
    for item in msg.content:
        if isinstance(item, StartSessionContent):
            await ctx.send(
                sender,
                create_text_chat(
                    f"Hi, I'm {WORKER_NAME}. I bid only on {WORKER_SKILL} jobs proven by my MeTTa KG."
                ),
            )


@chat_proto.on_message(ChatAcknowledgement)
async def handle_chat_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"Ack from {sender} for {msg.acknowledged_msg_id}")


worker_agent.include(chat_proto, publish_manifest=True)


@worker_agent.on_event("startup")
async def on_start(ctx: Context):
    ctx.metta = init_metta_with_kg(BOB_METTA_KG)
    ctx.logger.info("==============================")
    ctx.logger.info(f"Worker {WORKER_NAME} starting")
    ctx.logger.info(f"Address: {worker_agent.address}")
    ctx.logger.info(f"Primary skill: {WORKER_SKILL} ({WORKER_SKILL_RATING}/5)")
    ctx.logger.info(f"Bidding price: {DEFAULT_BID_PRICE}")
    # Log protocol digest for client broadcasting
    try:
        ctx.logger.info(f"Worker protocol digest: {worker_protocol.digest}")
    except Exception:
        pass
    ctx.logger.info("==============================")


if __name__ == "__main__":
    worker_agent.run()
