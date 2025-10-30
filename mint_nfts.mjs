import fs from "fs";
import { Connection, clusterApiUrl, Keypair } from "@solana/web3.js";
import { Metaplex, keypairIdentity } from "@metaplex-foundation/js";
import nacl from "tweetnacl";
import bs58 from "bs58";

const DEVNET = clusterApiUrl("devnet");
const connection = new Connection(DEVNET, "finalized");

function loadKeypair(path = "devnet_wallet.json") {
  const raw = fs.readFileSync(path, "utf8").trim();
  let secretKeyBytes;

  try {
    const parsed = JSON.parse(raw);
    if (Array.isArray(parsed)) {
      // Case A: JSON array of numbers
      const arr = Uint8Array.from(parsed);
      if (arr.length === 64) {
        secretKeyBytes = arr;
      } else if (arr.length === 32) {
        // 32-byte seed -> derive 64-byte secret key
        const kp = nacl.sign.keyPair.fromSeed(arr);
        secretKeyBytes = Uint8Array.from(kp.secretKey);
      } else {
        throw new Error(`Unsupported key array length: ${arr.length}. Expected 32 or 64.`);
      }
    } else if (typeof parsed === "object" && parsed !== null) {
      // Case B: object with base58 string under common keys
      const b58 = parsed.secretKey || parsed.privateKey || parsed.key || null;
      if (!b58 || typeof b58 !== "string") throw new Error("Unsupported key object format");
      const arr = bs58.decode(b58);
      if (arr.length === 64) secretKeyBytes = arr;
      else if (arr.length === 32) secretKeyBytes = Uint8Array.from(nacl.sign.keyPair.fromSeed(arr).secretKey);
      else throw new Error(`Unsupported decoded key length: ${arr.length}.`);
    } else if (typeof parsed === "string") {
      // Case C: raw base58 string inside JSON quotes
      const arr = bs58.decode(parsed);
      if (arr.length === 64) secretKeyBytes = arr;
      else if (arr.length === 32) secretKeyBytes = Uint8Array.from(nacl.sign.keyPair.fromSeed(arr).secretKey);
      else throw new Error(`Unsupported decoded key length: ${arr.length}.`);
    } else {
      throw new Error("Unrecognized key file format");
    }
  } catch (e) {
    // Case D: raw base58 string file (not JSON)
    try {
      const arr = bs58.decode(raw);
      if (arr.length === 64) secretKeyBytes = arr;
      else if (arr.length === 32) secretKeyBytes = Uint8Array.from(nacl.sign.keyPair.fromSeed(arr).secretKey);
      else throw e;
    } catch (e2) {
      throw new Error(`Failed to parse keypair from ${path}: ${e2.message}`);
    }
  }

  return Keypair.fromSecretKey(secretKeyBytes);
}

async function mintSkillNft(metaplex, { name, uri }) {
  const { nft } = await metaplex.nfts().create(
    {
      uri, // pre-hosted metadata JSON (IPFS/Arweave)
      name,
      symbol: "SKILL",
      sellerFeeBasisPoints: 0,
      isMutable: true,
    },
    { commitment: "finalized" }
  );

  const mintAddress = nft.mint.address.toBase58();
  const goldenLink = `https://solscan.io/token/${mintAddress}?cluster=devnet`;
  console.log(`✅ SUCCESS! ${name}`);
  console.log(`Mint Address: ${mintAddress}`);
  console.log(`🔗 GOLDEN LINK: ${goldenLink}\n`);
  return { mintAddress, goldenLink };
}

async function main() {
  const payer = loadKeypair("devnet_wallet.json");
  const metaplex = Metaplex.make(connection).use(keypairIdentity(payer));

  console.log(`Payer: ${payer.publicKey.toBase58()}\n`);

  const DEFAULT_METADATA_URI = "https://arweave.net/EXAMPLE_METADATA_HASH_FOR_SKILL";

  const alice = await mintSkillNft(metaplex, {
    name: "Python Skill - Alice",
    uri: DEFAULT_METADATA_URI,
  });

  const bob = await mintSkillNft(metaplex, {
    name: "Solidity Skill - Bob",
    uri: DEFAULT_METADATA_URI,
  });

  console.log("📋 Final Links to use in worker_agent.py:");
  console.log(`ALICE_NFT_LINK = "${alice.goldenLink}"`);
  console.log(`BOB_NFT_LINK = "${bob.goldenLink}"`);
}

main().catch((e) => {
  console.error("Minting failed:", e);
  process.exit(1);
});


