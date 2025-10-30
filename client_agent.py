# client_agent.py

import os
import re
import logging
from datetime import datetime
from uuid import uuid4
from typing import List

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

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger("client")


def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    content = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(timestamp=datetime.utcnow(), msg_id=uuid4(), content=content)


CLIENT_NAME = os.getenv("CLIENT_NAME", "Client")
CLIENT_SEED = os.getenv("CLIENT_SEED", "client-seed-phrase")
CLIENT_PORT = int(os.getenv("CLIENT_PORT", "8010"))

# Optional: direct worker addresses (comma-separated) to send JobRequest directly in addition to broadcast
WORKER_ADDRESSES: List[str] = [a.strip() for a in os.getenv("WORKER_ADDRESSES", "").split(",") if a.strip()]

# Protocol digest for broadcast; obtain from worker logs (Worker protocol digest: ...)
BROADCAST_DIGEST = os.getenv("BROADCAST_DIGEST", "")


client_protocol = Protocol("TransparentMatchmakerClient")


@client_protocol.on_message(model=Bid)
async def on_bid(ctx: Context, sender: str, msg: Bid):
    ctx.logger.info(
        f"Got a bid from {msg.worker_address} for {msg.price}! Proof: {msg.metta_proof} | On-chain: {msg.onchain_credential}"
    )
    # If coming via ASI:One chat session, mirror to chat user (if stored)
    last_user = ctx.storage.get(str(ctx.session))
    if last_user:
        response = (
            f"\n🏆 **VERIFIED BID RECEIVED!** 🏆\n\n"
            f"---\n\n"
            f"**👤 Worker:** {msg.worker_address}\n\n"
            f"**💰 Price:** **{msg.price} USDC**\n\n"
            f"**✅ Verification Layers:**\n\n"
            f"🧠 **Logical Proof (MeTTa):**\n\n``{msg.metta_proof}``\n\n"
            f"🔗 **On-Chain Proof (Solana NFT):**\n\n[**View Credential on Solscan** ↗]({msg.onchain_credential})\n\n"
            f"---\n"
        )
        await ctx.send(last_user, create_text_chat(response))


client_agent = Agent(
    name=f"{CLIENT_NAME}ClientAgent",
    seed=CLIENT_SEED,
    port=CLIENT_PORT,
    mailbox=True,
    publish_agent_details=True,
)

client_agent.include(client_protocol)

# ASI:One chat protocol for user interaction
chat_proto = Protocol(spec=chat_protocol_spec)


@chat_proto.on_message(ChatMessage)
async def handle_chat(ctx: Context, sender: str, msg: ChatMessage):
    ctx.storage.set(str(ctx.session), sender)
    await ctx.send(sender, ChatAcknowledgement(timestamp=datetime.utcnow(), acknowledged_msg_id=msg.msg_id))

    for item in msg.content:
        if isinstance(item, StartSessionContent):
            await ctx.send(
                sender,
                create_text_chat(
                    (
                        "👋 Welcome to the **Metta Gig Agent**! I connect you to verified developers.\n\n"
                        "Ask for a skill to begin, e.g., **Python** or **Solidity**.\n"
                        "Example: `I need a Python developer` — I’ll broadcast your request across the Agentverse."
                    )
                ),
            )
            continue

        if isinstance(item, TextContent):
            text = item.text.strip()
            low = text.lower()

            # Beautified greeting/help
            if low in {"hi", "hello", "help", "hey"}:
                welcome = (
                    "👋 Welcome to the **Metta Gig Agent**! I connect you to verified developers.\n\n"
                    "To get started, please request: **Python** or **Solidity**.\n"
                    "Example: `I need a Python developer`"
                )
                await ctx.send(sender, create_text_chat(welcome))
                continue
            # naive parse for skill: pick last word if pattern matches, else default
            skill = parse_skill(text)
            title = f"Job: {skill} needed"
            req = JobRequest(title=title, required_skill=skill)

            # broadcast using protocol digest if provided
            if BROADCAST_DIGEST:
                try:
                    ctx.logger.info(f"Broadcasting job request for skill '{skill}' on digest '{BROADCAST_DIGEST}'")
                    await ctx.broadcast(BROADCAST_DIGEST, req)
                except Exception as e:
                    ctx.logger.warning(f"Broadcast failed: {e}")
            else:
                ctx.logger.info("No BROADCAST_DIGEST set; skipping broadcast and using direct sends only")

            # direct send to known worker addresses if provided
            for addr in WORKER_ADDRESSES:
                try:
                    await ctx.send(addr, req)
                    ctx.logger.info(f"Sent direct JobRequest to {addr}")
                except Exception as e:
                    ctx.logger.warning(f"Direct send to {addr} failed: {e}")

            await ctx.send(
                sender,
                create_text_chat(
                    f"🔍 Job Request initiated for skill: **{skill}**. Broadcasting across the Agentverse..."
                ),
            )


@chat_proto.on_message(ChatAcknowledgement)
async def handle_chat_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"Ack from {sender} for {msg.acknowledged_msg_id}")


def parse_skill(text: str) -> str:
    # simple heuristic: look for known skills, default to 'Python'
    candidates = [
        "python",
        "solidity",
        "web-scraping",
        "rust",
        "typescript",
        "react",
        "go",
    ]
    low = text.lower()
    for c in candidates:
        if re.search(rf"\b{re.escape(c)}\b", low):
            return c.capitalize() if c != "web-scraping" else "Web-Scraping"
    return "Python"


client_agent.include(chat_proto, publish_manifest=True)


@client_agent.on_event("startup")
async def on_start(ctx: Context):
    ctx.logger.info("==============================")
    ctx.logger.info("Client starting")
    ctx.logger.info(f"Address: {client_agent.address}")
    if WORKER_ADDRESSES:
        ctx.logger.info(f"Configured direct worker addresses: {WORKER_ADDRESSES}")
    if BROADCAST_DIGEST:
        ctx.logger.info(f"Broadcast digest: {BROADCAST_DIGEST}")
    else:
        ctx.logger.info("Broadcast digest not set; will rely on direct sends if provided")
    ctx.logger.info("==============================")


if __name__ == "__main__":
    client_agent.run()
