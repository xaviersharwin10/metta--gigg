# Metta Gig

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)

Transparent Matchmaker: a decentralized skill market with verifiable matching using uAgents + MeTTa.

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

3. Run Worker (Alice)
```
export WORKER_NAME=Alice
export WORKER_AGENT_ID=alice_agent_address
python worker_agent.py
```

4. Run Client
```
python client_agent.py
```

5. In ASI:One, open the Client agent via Chat Protocol and type:
```
I need a Python developer
```
You should see a bid from Alice with a MeTTa proof.

## Files
- `models.py`: shared `JobRequest`, `Bid` models
- `worker_agent.py`: MeTTa-powered worker that proves skills and bids
- `client_agent.py`: ASI:One chat-enabled client that broadcasts/sends job requests and prints bids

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
- Alice logs “MeTTa query SUCCESS!” and the client chat shows a bid from Alice.
- Bob logs “MeTTa query FAILED. Not bidding.” and stays silent.

## Environment variables
See `ENV.EXAMPLE`. Key settings:
- `CLIENT_NAME`, `CLIENT_SEED`, `CLIENT_PORT`, `BROADCAST_TOPIC`
- `WORKER_NAME`, `WORKER_AGENT_ID`, `WORKER_AGENT_SEED`, `WORKER_PORT`, `DEFAULT_BID_PRICE`
- `WORKER_ADDRESSES` (optional, comma-separated addresses for direct send)


