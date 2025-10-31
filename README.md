# Metta Gig

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

Transparent Matchmaker: a decentralized skill market with verifiable matching using uAgents + MeTTa.

Metta Gig replaces black‑box marketplace matching with proof‑carrying bids from autonomous agents. Clients broadcast jobs; workers respond only when their MeTTa Knowledge Graph can prove the required skill, and include an on‑chain credential (Solana NFT) link for auditable verification.

## Problem → Solution
- High fees and opaque matching plague centralized gig platforms.
- Our agents provide: (1) transparent, logic‑based matching (MeTTa proofs), (2) verifiable on‑chain credentials (Solana NFT), (3) open discovery and chat via Agentverse + ASI:One.
- Result: lower costs, higher trust, and fair, auditable selection for both clients and workers.

## End‑to‑End Value Proposition

| User Persona | Real‑World Scenario | Quantifiable Impact |
| :-- | :-- | :-- |
| **🧑‍💼 Client (Hiring Manager)** | Types "I need python." in ASI:One; receives proof‑carrying bids with MeTTa reasoning and Solana credential links. | **Time‑to‑first‑bid < 2 min**, 20–40% fee savings vs. marketplaces, audit‑ready selection trail. |
| **👩‍💻 Worker (Freelancer)** | Publishes skills in MeTTa; responds only when query proves capability; includes on‑chain NFT credential. | **Higher win‑rate** from verified bids, 0% platform take on escrow, portable, reusable credentials. |
| **🏢 Marketplace/Enterprise** | Integrates uAgents + MeTTa; enables internal talent markets with verifiable proofs. | **Fewer disputes** (proofs), compliance‑friendly audit logs, faster internal matching cycles. |
| **🔐 Compliance/Security** | Needs transparent decision trails for audits. | **End‑to‑end traceability**: formal MeTTa proofs + immutable Solana links per bid. |
| **🧩 Developer/Ecosystem** | Extends agents, adds escrow, reputation, or payments. | **Composable stack** (uAgents, Chat, MeTTa, Solana); rapid verticalization, low integration cost. |

### Future Value Propositions (Roadmap)

| User Persona | Future Capability | Strategic Impact |
| :-- | :-- | :-- |
| **🧑‍💼 Client** | **AI‑Powered Smart Matching:** Auto‑ranked workers by project completion rates, ratings, and skill proficiency. | **70% faster hiring**, 30–50% better candidate‑job fit, reduced time‑to‑productivity. |
| **👩‍💻 Worker** | **Dynamic Reputation System:** On‑chain rating aggregation, project stats, and portable credentials. | **2x higher conversion**, trust‑based premium pricing, cross‑platform credential portability. |
| **🏢 Enterprise** | **White‑Label Internal Marketplaces:** Custom rules, approval workflows, and B2B HR integrations. | **90% reduction in external recruitment costs**, internal talent optimization, seamless talent mobility. |
| **🤝 Marketplaces** | **Multi‑Chain Credential Anchoring:** Ethereum, Cosmos, and Solana support with dispute resolution. | **Global reach**, blockchain‑agnostic adoption, automated arbitration with MeTTa proofs. |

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
 
```mermaid
 sequenceDiagram
    participant U as User (ASI:One Chat)
    participant C as Client Agent
    participant A as Agentverse (Network)
    participant W as Worker Agent (Alice)
    participant M as MeTTa (Alice's Reasoning)
    participant S as Solana (NFT Truth Layer)

    U->>C: "I need a python developer"
    activate C
    C->>U: Acknowledgment ("🔍 Job Request initiated...")
    C->>A: Broadcast JobRequest("Python")
    deactivate C

    A->>W: JobRequest("Python")
    activate W
    W->>M: Query("Has skill 'Python'?")
    activate M
    Note over M,S: Verification of permanent credential link
    M->>S: Verify Solana minted NFT (8L...xyz)
    activate S
    S-->>M: NFT Data (skill: Python) is immutable
    deactivate S
    M-->>W: Logical Proof ("(Skill 'alice' 'Python') is True")
    deactivate M
    
    W->>C: Bid(Price: 50.0, Proof: MeTTa, Link: Solana URL)
    deactivate W
    
    activate C
    C->>U: Display Verified Bid
    deactivate C
```


## Quickstart

1) Python deps
```
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

2) (Optional) Mint Solana credentials (devnet)
```
# Requires Node >= 18
npm i @solana/web3.js @metaplex-foundation/js tweetnacl bs58
# Place your devnet keypair as devnet_wallet.json (array or base58 supported)
node mint_nfts.mjs
# Copy the printed ALICE_NFT_LINK / BOB_NFT_LINK into workers or export env vars:
export ALICE_NFT_LINK="https://solscan.io/token/…?cluster=devnet"
export BOB_NFT_LINK="https://solscan.io/token/…?cluster=devnet"
```

3) Run Worker (Alice)
```
export WORKER_NAME=Alice
export WORKER_AGENT_ID=alice_agent_address
python worker_agent.py
```

4) Run Client
```
python client_agent.py
```

In ASI:One, open the Client agent via Chat Protocol and type: `I need a Python developer`.

## Files
- `models.py` — shared `JobRequest`, `Bid`
- `worker_agent.py` — MeTTa‑powered worker (Alice)
- `worker_agent_bob.py` — MeTTa‑powered worker (Bob)
- `client_agent.py` — ASI:One chat client/broadcaster
- `mint_nfts.mjs` — Solana devnet NFT minter (optional)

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

## Future Enhancements

### Core Platform Features
- **Smart Matching Algorithm:** AI-powered worker selection based on historical project data, completion rates, ratings, and skill proficiency scores
- **Reputation System:** Cumulative on-chain ratings, project completion statistics, and client feedback aggregated from previous jobs
- **Dynamic Pricing:** Automatic bid adjustments based on worker experience, demand, and market rates
- **Escrow Integration:** Smart contract escrow for automatic payment on job completion with milestone tracking

### Advanced MeTTa Reasoning
- **Complex Skill Queries:** Support nested skill combinations, experience levels (junior/senior), and multi-dimensional expertise
- **Semantic Understanding:** LLM-enhanced job description parsing for better skill extraction and matching
- **Contextual Matching:** Consider project complexity, domain expertise, and temporal availability

### Platform Expansion
- **Enterprise Gateway:** White-label solution for internal talent marketplaces with custom rules and approval workflows
- **Multi-Chain Support:** Expand credential anchoring beyond Solana to Ethereum, Cosmos, and other chains
- **Mobile App:** Native iOS/Android interfaces for workers and clients
- **B2B Integrations:** API for existing HR systems, job boards, and freelance platforms

### Compliance & Security
- **Audit Dashboard:** Real-time compliance monitoring with proof-of-matching trails
- **Dispute Resolution:** On-chain arbitration mechanisms with MeTTa-verifiable evidence
- **KYC/AML:** Optional identity verification layer for enterprise clients
