# client_agent.py

import os
import time
import json
import requests
from datetime import datetime
from uuid import uuid4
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

AGENTVERSE_ADDRESS = "agent1q24d3gw03artjsdwnequlyspatytrqv0avu30590225dm6u4x564vp7p824"

# ASI:One LLM Integration
class ASIOneLLM:
    """ASI:One LLM integration for understanding user context"""
    
    def __init__(self, api_key: str = None):
        self.api_key = api_key or ""
        self.base_url = "https://api.asi.one/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
    
    async def understand_user_request(self, user_message: str) -> dict:
        """Use ASI:One LLM to understand user request and extract skill requirements"""
        
        prompt = f"""You are an intelligent job matching assistant. Analyze the user's request and determine what type of developer they need.

Available skills: Python, Solidity

User request: "{user_message}"

Respond with a JSON object containing:
{{
    "skill": "Python" or "Solidity" or null,
    "confidence": 0.0 to 1.0,
    "reasoning": "Brief explanation of why this skill was chosen",
    "is_job_request": true/false,
    "original_intent": "What the user actually wants"
}}

Examples:
- "I need a Python developer" → {{"skill": "Python", "confidence": 0.95, "reasoning": "Explicitly mentioned Python", "is_job_request": true, "original_intent": "Looking for Python developer"}}
- "Looking for someone to build smart contracts" → {{"skill": "Solidity", "confidence": 0.9, "reasoning": "Smart contracts require Solidity", "is_job_request": true, "original_intent": "Looking for smart contract developer"}}
- "Hello" → {{"skill": null, "confidence": 0.0, "reasoning": "Not a job request", "is_job_request": false, "original_intent": "Greeting"}}
- "I need help with Java" → {{"skill": null, "confidence": 0.0, "reasoning": "Java not available, only Python/Solidity", "is_job_request": true, "original_intent": "Looking for Java developer"}}

Respond only with valid JSON:"""

        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json={
                    "model": "asi1-mini",
                    "messages": [{"role": "user", "content": prompt}],
                    "temperature": 0.1,
                    "max_tokens": 200
                },
                timeout=10
            )
            
            if response.status_code == 200:
                result = response.json()
                content = result["choices"][0]["message"]["content"].strip()
                
                # Try to parse JSON response
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    # Fallback if JSON parsing fails
                    return {
                        "skill": None,
                        "confidence": 0.0,
                        "reasoning": "Failed to parse LLM response",
                        "is_job_request": False,
                        "original_intent": user_message
                    }
            else:
                print(f"ASI:One API error: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"ASI:One LLM error: {e}")
            return None

# Create the client agent
client_agent = Agent(
    name="client_agent",
    seed="client-agent-seed-phrase-1234567890",
    port=8006,
    mailbox=True,
    publish_agent_details=True
)

# Create chat protocol
chat_proto = Protocol(spec=chat_protocol_spec)

# Initialize ASI:One LLM
llm = ASIOneLLM()

def create_text_chat(text: str, end_session: bool = False) -> ChatMessage:
    """Create a text chat message."""
    content = [TextContent(type="text", text=text)]
    if end_session:
        content.append(EndSessionContent(type="end-session"))
    return ChatMessage(
        timestamp=datetime.utcnow(),
        msg_id=uuid4(),
        content=content,
    )

@chat_proto.on_message(ChatMessage)
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    """Handle incoming chat messages from ASI:One."""
    ctx.logger.info(f"📨 Chat message from {sender}")
    ctx.logger.info(f"📨 Message content: {msg.content}")
    ctx.logger.info(f"📨 Message type: {type(msg.content)}")
    ctx.storage.set(str(ctx.session), sender)
    
    # Send acknowledgement
    await ctx.send(
        sender,
        ChatAcknowledgement(
            timestamp=datetime.utcnow(),
            acknowledged_msg_id=msg.msg_id
        ),
    )
    
    # Process message content
    ctx.logger.info(f"📨 Processing {len(msg.content)} content items")
    for i, item in enumerate(msg.content):
        ctx.logger.info(f"📨 Content item {i}: {type(item)} - {item}")
        if isinstance(item, StartSessionContent):
            ctx.logger.info(f"🎬 Start session from {sender}")
            welcome_msg = """Welcome to the Transparent Matchmaker! 🎯

I help you find skilled developers using transparent, verifiable matching.

Available skills:
• Python developers
• Solidity developers

Just type: "I need a Python developer" or "Looking for Solidity expertise"

How can I help you today?"""
            await ctx.send(sender, create_text_chat(welcome_msg))
            continue
            
        elif isinstance(item, TextContent):
            user_query = item.text.strip()
            ctx.logger.info(f"💬 Query: {user_query}")
            
            # Use ASI:One LLM to understand the request
            ctx.logger.info("🤖 Analyzing request with ASI:One LLM...")
            analysis = await llm.understand_user_request(user_query)
            
            if analysis is None:
                ctx.logger.error("❌ Failed to analyze request with LLM")
                error_msg = "❌ Sorry, I'm having trouble understanding your request. Please try again!"
                await ctx.send(sender, create_text_chat(error_msg))
                continue
            
            ctx.logger.info(f"🧠 LLM Analysis: {analysis}")
            
            # Check if it's a job request
            if not analysis.get("is_job_request", False):
                if analysis.get("original_intent") == "Greeting":
                    welcome_msg = """Welcome to the Transparent Matchmaker! 🎯

I help you find skilled developers using transparent, verifiable matching.

Available skills:
• Python developers
• Solidity developers

Just tell me what kind of developer you need!"""
                    await ctx.send(sender, create_text_chat(welcome_msg))
                else:
                    response_msg = f"Hi! I understand you're looking for: {analysis.get('original_intent', 'help')}. I can help you find Python or Solidity developers. What do you need?"
                    await ctx.send(sender, create_text_chat(response_msg))
                continue
            
            # Check if we have a recognized skill
            skill = analysis.get("skill")
            confidence = analysis.get("confidence", 0.0)
            reasoning = analysis.get("reasoning", "")
            
            if skill is None:
                ctx.logger.info(f"❌ No recognized skill found. Reasoning: {reasoning}")
                error_msg = f"❌ {reasoning}. I can only help you find Python or Solidity developers. Please try again!"
                await ctx.send(sender, create_text_chat(error_msg))
                continue
            
            # Send acknowledgment with LLM reasoning
            ack_msg = f"✅ {reasoning}\n\nSearching for freelancers with skill: {skill}..."
            await ctx.send(sender, create_text_chat(ack_msg))
            
            # Create and broadcast job request
            try:
                job_request = JobRequest(required_skill=skill)
                await ctx.broadcast(AGENTVERSE_ADDRESS, job_request)
                ctx.logger.info(f"✅ Broadcasted job request for {skill} developers to {AGENTVERSE_ADDRESS}")
                
                # Set a timeout to check for bids after 5 seconds
                import asyncio
                await asyncio.sleep(3)  # Wait 3 seconds for bids
                
                # Check if any bids were received (this is a simple check)
                # In a real implementation, you'd track this properly
                no_bids_msg = f"🔍 No bids received yet for {skill} developers. This could mean:\n• No workers are currently online\n• No workers have this skill\n• Workers are still processing the request\n\nTry again in a few moments or check if worker agents are running!"
                await ctx.send(sender, create_text_chat(no_bids_msg))
                
            except Exception as e:
                ctx.logger.error(f"❌ Failed to broadcast job request: {e}")
                error_msg = f"❌ Failed to broadcast job request: {str(e)}"
                await ctx.send(sender, create_text_chat(error_msg))
            
        elif isinstance(item, EndSessionContent):
            ctx.logger.info(f"👋 End session from {sender}")
            goodbye_msg = "Thank you for using the Transparent Matchmaker! Feel free to return anytime. 👋"
            await ctx.send(sender, create_text_chat(goodbye_msg, end_session=True))
            
        else:
            ctx.logger.warning(f"⚠️ Unexpected content type from {sender}: {type(item)}")
            # Try to handle as plain text if it's a string
            if hasattr(item, 'text'):
                user_query = str(item.text).strip().lower()
                ctx.logger.info(f"💬 Fallback processing: {user_query}")
                
                # Check for skill keywords
                if any(keyword in user_query for keyword in ["python", "py"]):
                    skill = "Python"
                    ctx.logger.info(f"🎯 Detected skill (fallback): {skill}")
                elif any(keyword in user_query for keyword in ["solidity", "sol", "smart contract"]):
                    skill = "Solidity"
                    ctx.logger.info(f"🎯 Detected skill (fallback): {skill}")
                else:
                    ctx.logger.info(f"❌ No recognized skill found in fallback: {user_query}")
                    error_msg = "❌ Sorry, I only understand requests for 'Python' or 'Solidity' developers. Please try again!"
                    await ctx.send(sender, create_text_chat(error_msg))
                    continue
                
                # Send acknowledgment
                ack_msg = f"✅ Searching for freelancers with skill: {skill}..."
                await ctx.send(sender, create_text_chat(ack_msg))
                
                # Create and broadcast job request
                try:
                    job_request = JobRequest(required_skill=skill)
                    await ctx.broadcast(AGENTVERSE_ADDRESS, job_request)
                    ctx.logger.info(f"✅ Broadcasted job request for {skill} developers to {AGENTVERSE_ADDRESS}")
                except Exception as e:
                    ctx.logger.error(f"❌ Failed to broadcast job request: {e}")
                    error_msg = f"❌ Failed to broadcast job request: {str(e)}"
                    await ctx.send(sender, create_text_chat(error_msg))
            else:
                # Send generic error for unrecognized content
                error_msg = "❌ I didn't understand that message. Please try asking for 'Python' or 'Solidity' developers."
                await ctx.send(sender, create_text_chat(error_msg))

@chat_proto.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    """Handle chat acknowledgements."""
    ctx.logger.info(f"✅ Ack from {sender} for {msg.acknowledged_msg_id}")

@client_agent.on_message(model=Bid)
async def handle_bid(ctx: Context, sender: str, msg: Bid):
    """Handle incoming bids from worker agents."""
    ctx.logger.info(f"Received bid from {msg.worker_name}: ${msg.price}")
    
    response = f"""🎉 *New Bid Received!*

*From:* {msg.worker_name}
*Price:* {msg.price} USDC
*Verification:*
* *Logical Proof (MeTTa):* {msg.metta_proof}
* *On-Chain Proof (Solana):* {msg.onchain_credential}"""
    
    # Send to the original requester (stored in session)
    session_key = str(ctx.session)
    if session_key in ctx.storage:
        requester = ctx.storage.get(session_key)
        await ctx.send(requester, create_text_chat(response))
        ctx.logger.info(f"Sent bid response to {requester}")


# Include protocol
client_agent.include(chat_proto, publish_manifest=True)

@client_agent.on_event("startup")
async def startup(ctx: Context):
    """Initialize the client agent."""
    ctx.logger.info("=" * 60)
    ctx.logger.info("🚀 Transparent Matchmaker Client Agent Starting...")
    ctx.logger.info("=" * 60)
    ctx.logger.info(f"📡 Agent Address: {client_agent.address}")
    ctx.logger.info(f"🌐 HTTP Port: {client_agent._port}")
    ctx.logger.info("💬 Chat Protocol: Enabled (ASI:One compatible)")
    ctx.logger.info("=" * 60)

if __name__ == "__main__":
    print("Starting Client Agent...")
    print(f"Agent address: {client_agent.address}")
    print("Connect to ASI:One and send messages like 'I need a Python developer'")
    client_agent.run()
