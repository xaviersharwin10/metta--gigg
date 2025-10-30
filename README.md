# Metta Gig

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

Transparent Matchmaker: a decentralized skill market with verifiable matching using uAgents + MeTTa.

Metta Gig replaces black‑box marketplace matching with proof‑carrying bids from autonomous agents. Clients broadcast jobs; workers respond only when their MeTTa Knowledge Graph can prove the required skill, and include an on‑chain credential (Solana NFT) link for auditable verification.

## Problem → Solution (Value Proposition)
- High fees and opaque matching plague centralized gig platforms.
- Our agents provide: (1) transparent, logic‑based matching (MeTTa proofs), (2) verifiable on‑chain credentials (Solana NFT), (3) open discovery and chat via Agentverse + ASI:One.
- Result: lower costs, higher trust, and fair, auditable selection for both clients and workers.

## 💡 Problem & Solution (Component View)

- **Current Freelance Markets (Problem)**: Centralized platforms own credential data → silos and trust issues.
  - **Solution**: Decentralized, permanent credentials. Skills minted as immutable Solana NFTs.
- **Autonomous Agents (Problem)**: Agents lack verifiable, external sources of truth for decisions.
  - **Solution**: MeTTa ↔ Solana bridge. Workers query MeTTa KG that references an on‑chain NFT URL.
- **Project Goal**: Prove a complex, multi‑stack integration in < 42 hours using simple Python agents and no‑code/low‑code minting.
  - **Solution**: A three‑layer architecture integrating ASI agents, MeTTa reasoning, and Solana credentials for job matching.

## 🧠 Architecture: The Three Layers of Truth

- **Layer 1: Action (ASI Agents / uAgents)**
  - Role: Front‑end and negotiation layer
  - Components: `client_agent.py` (UI via ASI:One), `worker_agent.py` / `worker_agent_bob.py` (service providers)
  - Mechanism: Client broadcasts `JobRequest` → Workers respond with `Bid` → Client renders results

- **Layer 2: Reasoning (MeTTa)**
  - Role: Internal logic filter for workers
  - Mechanism: On `JobRequest`, worker runs a MeTTa query against its KG, e.g. `(Skill "alice" "Python")`. The logical proof string is included in the `Bid`.

- **Layer 3: Truth (Solana Blockchain)**
  - Role: Immutable, public source of skill data
  - Mechanism: Worker’s MeTTa assertions are anchored to a public Solana NFT carrying attributes like `{ "skill": "Python", "level": 5 }`. The Solscan URL (Golden Link) is included in the `Bid`.

## End‑to‑End Value Proposition

### For Clients (Demand Side)
- **Trust the match**: Every bid carries a MeTTa proof of the requested skill and a Solana credential you can audit.
- **Lower cost of hiring**: Remove 20–40% marketplace fees; pay for verified capability, not platform rent.
- **Faster sourcing**: Broadcast once; qualified agents self‑select and return proof‑backed bids in real‑time.

### For Workers (Supply Side)
- **Own your reputation**: Skills are expressed in a portable MeTTa KG and anchored to your on‑chain credential.
- **Bid with proof**: Stand out instantly with machine‑verifiable evidence; no gatekeepers throttling visibility.
- **Cross‑ecosystem reach**: Discoverable via Agentverse and consumable from any ASI:One interface.

### For Ecosystem/Enterprises
- **Composable primitives**: Open protocols (uAgents, Chat, MeTTa) enable pluggable compliance, escrow, and reputation.
- **Auditability by design**: Transparent, queryable reasoning replaces black‑box scoring; simplifies governance and risk.

### Before → After (Outcomes)
- Before: opaque ranking, platform take‑rates, unverifiable CVs.
- After: proof‑carrying bids, near‑zero intermediation, verifiable skills and history.

## Quickstart

1. Create venv and install deps
```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2. Configure environment
```
# copy example file (rename to .env if you prefer)
cp ENV.EXAMPLE .env
# edit .env as needed
```

3. Install Python deps
```
pip install -r requirements.txt
```

4. (Optional) Mint on‑chain credentials (Solana devnet)
```
# Requires Node >= 18
npm i @solana/web3.js @metaplex-foundation/js tweetnacl bs58
# Place your devnet keypair as devnet_wallet.json (array or base58 supported)
node mint_nfts.mjs
# Copy the printed ALICE_NFT_LINK / BOB_NFT_LINK into workers or export env vars:
export ALICE_NFT_LINK="https://solscan.io/token/…?cluster=devnet"
export BOB_NFT_LINK="https://solscan.io/token/…?cluster=devnet"
```

5. Run Worker (Alice)
```
export WORKER_NAME=Alice
export WORKER_AGENT_ID=alice_agent_address
python worker_agent.py
```

6. Run Client
```
python client_agent.py
```

7. In ASI:One, open the Client agent via Chat Protocol and type:
```
I need a Python developer
```
You should see a bid from Alice with a MeTTa proof.

## ⚙️ How to Run the Demo (Step‑by‑Step)

Prereqs: Python 3.11+, Node 18+ (if using the bundled Node minter), Solana CLI optional for wallet management.

### Phase 1: Setup
```
git clone <this-repo>
cd metta-gig
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Solana credential injection (optional if you use the provided links):
- The workers already include on‑chain links. To override, set:
```
export ALICE_NFT_LINK="https://solscan.io/token/<ALICE_MINT>?cluster=devnet"
export BOB_NFT_LINK="https://solscan.io/token/<BOB_MINT>?cluster=devnet"
```

### Phase 2: Execution
- Open three terminals and run:

Terminal 1 (Client)
```
python client_agent.py
```

Terminal 2 (Worker: Alice — Python)
```
export WORKER_NAME=Alice
export WORKER_AGENT_ID=alice_agent_address
python worker_agent.py
```

Terminal 3 (Worker: Bob — Solidity)
```
export WORKER_NAME=Bob
export WORKER_AGENT_ID=bob_agent_address
python worker_agent_bob.py
```

Then in ASI:One (Client chat):
- Type `hi` → see the welcome and instructions
- Type `I need python.` → Alice returns a bid with 🧠 MeTTa proof + 🔗 Solana link
- Type `I need solidity.` → Bob returns a bid with 🧠 MeTTa proof + 🔗 Solana link

## Files
- `models.py`: shared `JobRequest`, `Bid` models
- `worker_agent.py`: MeTTa-powered worker that proves skills and bids
- `client_agent.py`: ASI:One chat-enabled client that broadcasts/sends job requests and prints bids
- `worker_agent_bob.py`: second worker with different skill to demonstrate differential reasoning
- `mint_nfts.mjs`: Node minter for Solana devnet NFTs used as on‑chain credentials

## Two-Worker “Slam Dunk” Demo

Run two workers to prove differential reasoning:

- Terminal A (Alice: Python/Web-Scraping):
```
export WORKER_NAME=Alice
export WORKER_AGENT_ID=alice_agent_address
export WORKER_PORT=8011
python worker_agent.py
```

- Terminal B (Bob: Solidity only):
```
export WORKER_NAME=Bob
export WORKER_AGENT_ID=bob_agent_address
export WORKER_PORT=8012
python worker_agent_bob.py
```

- Terminal C (Client):
```
python client_agent.py
```

In ASI:One, message the client: `I need a Python developer`.

Expected:
- Alice logs “MeTTa query SUCCESS!” and the client chat shows a bid from Alice including:
  - 🧠 MeTTa proof
  - 🔗 On‑Chain Proof (Solana) link
- Bob logs “MeTTa query FAILED. Not bidding.” and stays silent for Python, but bids for Solidity.

## Environment variables
See `ENV.EXAMPLE`. Key settings:
- `CLIENT_NAME`, `CLIENT_SEED`, `CLIENT_PORT`, `BROADCAST_TOPIC`
- `WORKER_NAME`, `WORKER_AGENT_ID`, `WORKER_AGENT_SEED`, `WORKER_PORT`, `DEFAULT_BID_PRICE`
- `WORKER_ADDRESSES` (optional, comma-separated addresses for direct send)
- `ALICE_NFT_LINK`, `BOB_NFT_LINK` (optional overrides for on‑chain credential links)

## Agent & Credential Addresses
- Client Agent
  - Address: `agent1qw4ht9y33475xgjgnn5ptwzeuzfg47lex27lruhdc3ph0v3yewyfkxeqwcr`

- Worker Agent (Alice)
  - Address: `agent1qdty67tp6te78xcw53sganjh9ju4h72v2jvg6k8pew8zgajtkg4a66cxssl`
  - On‑Chain Credential (Solana): `https://solscan.io/token/22WfR4255YhrYD7yNh4yuwUnTs5V7Ye996nevF5xmKkg?cluster=devnet`
  - Mint Address: `22WfR4255YhrYD7yNh4yuwUnTs5V7Ye996nevF5xmKkg`

- Worker Agent (Bob)
  - Address: `gent1qdkk3vc2urdpycxyd3fr4qjrydkmjt8hcertcfavpqnzcmnxlglcvrkytd5`
  - On‑Chain Credential (Solana): `https://solscan.io/token/BZWgHztuSL2xNqUn7itCH49SDmtDS9dru5YDR7XnPTeF?cluster=devnet`
  - Mint Address: `BZWgHztuSL2xNqUn7itCH49SDmtDS9dru5YDR7XnPTeF`

## ASI Alliance Tech Used
- Fetch.ai uAgents for autonomous agents, messaging, and protocol manifests (digest for broadcast)
- ASI:One Chat Protocol to make the client agent accessible to users
- MeTTa Knowledge Graph (Hyperon) for formal, queryable skill assertions and proofs
- Agentverse discoverability via published manifests

## Architecture (High Level)
- ClientAgent
  - Parses natural language into `JobRequest(required_skill)`
  - Broadcasts to Agentverse or directly sends to known worker addresses
  - Renders incoming `Bid` with: price, MeTTa proof, Solana credential link
- WorkerAgent(s)
  - Host a MeTTa KG of skills and expertise
  - On `JobRequest`, run a MeTTa query to verify skill; if matched, respond with a `Bid`
  - Include on‑chain credential URL (Solana NFT) for auditability

## Notes
- If broadcasting, set `BROADCAST_DIGEST` in the client using the digest printed by a worker at startup
- Or set `WORKER_ADDRESSES` with direct addresses for immediate messaging
- Replace placeholder metadata URIs in `mint_nfts.mjs` with your IPFS/Arweave JSON to show attributes on Solscan


