import hashlib
import json
import time

# In-memory database to store insights metadata
# Key: insight_hash (str), Value: dict of metadata
INSIGHTS_DB = {}

# In-memory database to simulate recorded transactions/signatures
# Key: transaction_signature (str), Value: dict of transaction details
TRANSACTION_DB = {}

def compute_hash(data: str) -> str:
    """Helper function to calculate the SHA-256 hash of the input string."""
    return hashlib.sha256(data.encode('utf-8')).hexdigest()

def register_insight(creator_wallet: str, insight_data: str, price_usd: float, license_type: str, direct_parents: list = None) -> str:
    """
    Registers a new insight in the protocol.
    
    Args:
        creator_wallet (str): The wallet address of the creator.
        insight_data (str): The raw text data of the insight.
        price_usd (float): The purchase price in USD.
        license_type (str): 'view_only' or 'reuse_allowed'.
        direct_parents (list): A flat list of dicts specifying royalty share for parents.
                             e.g., [{"wallet": "0xParentX", "share": 20}]
    
    Returns:
        str: The SHA-256 hash of the insight_data (acting as the ID).
    """
    if license_type not in ('view_only', 'reuse_allowed'):
        raise ValueError("Invalid license_type. Must be 'view_only' or 'reuse_allowed'.")
    
    # Generate SHA-256 hash of the raw insight data
    insight_hash = compute_hash(insight_data)
    
    # Default direct_parents to empty list if none provided
    if direct_parents is None:
        direct_parents = []
        
    # Validate parents shares (sum should not exceed 100)
    total_parent_share = sum(parent.get('share', 0) for parent in direct_parents)
    if total_parent_share > 100:
        raise ValueError(f"Total parent shares ({total_parent_share}%) cannot exceed 100%.")

    # Store metadata in-memory
    INSIGHTS_DB[insight_hash] = {
        "creator_wallet": creator_wallet,
        "insight_data": insight_data,
        "price_usd": price_usd,
        "license_type": license_type,
        "direct_parents": direct_parents,
        "registered_at": time.time()
    }
    
    return insight_hash

def request_insight(buyer_wallet: str, insight_hash: str) -> dict:
    """
    Requests access to an insight. Intercepts the request and yields a 
    strict protocol-compliant x402 (Payment Required) JSON payload.
    
    Args:
        buyer_wallet (str): The wallet address of the buyer.
        insight_hash (str): The hash of the insight being requested.
        
    Returns:
        dict: The strict protocol-compliant x402 HTTP 402 payload structure.
    """
    if insight_hash not in INSIGHTS_DB:
        raise KeyError(f"Insight with hash {insight_hash} not found.")
        
    insight = INSIGHTS_DB[insight_hash]
    creator_wallet = insight["creator_wallet"]
    price_usd = insight["price_usd"]
    
    # Calculate base units (USDC has 6 decimal places, so 1 USD = 1,000,000 base units)
    base_units = int(price_usd * 1_000_000)
    
    # Formulate strict x402 JSON format
    x402_payload = {
        "x402Version": 1,
        "accepts": [
          {
            "scheme": "exact",
            "network": "pharos-mainnet",
            "maxAmountRequired": str(base_units),
            "resource": f"/insight/{insight_hash}",
            "payTo": creator_wallet,
            "asset": "USDC"
          }
        ]
      }
    
    print("\n[PROTOCOL INTERCEPT] x402 Interception Triggered!")
    print("--------------------------------------------------------------------------------")
    print("HTTP/1.1 402 Payment Required")
    print("Content-Type: application/json")
    print(json.dumps(x402_payload, indent=2))
    print("--------------------------------------------------------------------------------\n")
    
    return x402_payload

def verify_and_release(transaction_signature: str, insight_hash: str) -> str:
    """
    Verifies that payment has occurred, performs the micro-payment royalty splitting
    among the creator and parent wallets, and releases the unencrypted data payload.
    
    Args:
        transaction_signature (str): The mock cryptographic transaction hash/signature.
        insight_hash (str): The hash of the insight to release.
        
    Returns:
        str: The raw unencrypted insight data.
    """
    if insight_hash not in INSIGHTS_DB:
        raise KeyError(f"Insight with hash {insight_hash} not found.")
        
    insight = INSIGHTS_DB[insight_hash]
    price_usd = insight["price_usd"]
    creator_wallet = insight["creator_wallet"]
    parents = insight["direct_parents"]
    
    # Simulate verify step
    print(f"\n[SETTLEMENT] Verifying transaction signature: {transaction_signature}...")
    print("[SETTLEMENT] Signature validity checked. Simulating royalty distribution splits:")
    print("=" * 80)
    
    total_amount_usdc = price_usd
    remaining_share = 100
    
    # Distribute to parents
    parent_payouts = []
    for parent in parents:
        parent_wallet = parent["wallet"]
        share_pct = parent["share"]
        payout_amount = total_amount_usdc * (share_pct / 100.0)
        remaining_share -= share_pct
        parent_payouts.append((parent_wallet, share_pct, payout_amount))
        
    # Creator receives the remaining share
    creator_payout_amount = total_amount_usdc * (remaining_share / 100.0)
    
    # Log royalty breakdown
    print(f"Total Sale Price: ${total_amount_usdc:.6f} USDC")
    for parent_wallet, share_pct, payout_amount in parent_payouts:
        print(f" -> SPLIT Payout: {share_pct:3d}% to Parent Wallet ({parent_wallet}) = ${payout_amount:.6f} USDC")
        
    print(f" -> SPLIT Payout: {remaining_share:3d}% to Creator Wallet ({creator_wallet}) = ${creator_payout_amount:.6f} USDC")
    print("=" * 80)
    print("[SETTLEMENT] Royalty distribution complete. Releasing content payload...")
    
    return insight["insight_data"]

def run_hackathon_demo():
    """Seeds the in-memory database and executes the 3-step terminal flow demonstration."""
    print("================================================================================")
    # Highlight title
    print("             PHAROS NETWORK - INSIGHT ROYALTY PROTOCOL DEMONSTRATION            ")
    print("================================================================================")
    
    # 0. Seeding Phase
    print("\n[DEMO SEEDING] Registering initial network insights...")
    
    # Create parent insight owned by 0xParentX
    parent_wallet = "0xParentX"
    parent_data = "DeFi Liquidity Pool Analysis v1.0. Raw APY metrics across 12 chains."
    parent_price = 5.0
    parent_hash = register_insight(
        creator_wallet=parent_wallet,
        insight_data=parent_data,
        price_usd=parent_price,
        license_type="reuse_allowed"
    )
    print(f" -> Seeded Parent Insight: Hash={parent_hash} (Owned by {parent_wallet})")

    # Step 1: 0xCreatorA registers a derivative insight that references 0xParentX
    print("\n--------------------------------------------------------------------------------")
    print("STEP 1: Registering Derivative Insight")
    print("--------------------------------------------------------------------------------")
    
    creator_wallet = "0xCreatorA"
    derivative_data = "DeFi Alpha Signal: Leveraged arbitrage strategy using Uniswap/Sushiswap pool discrepancies."
    derivative_price = 10.0
    license_type = "view_only"
    
    # Define splits: 20% to ParentX
    splits = [{"wallet": parent_wallet, "share": 20}]
    
    print(f"Creator ({creator_wallet}) registers derivative insight referencing Parent ({parent_wallet}) for a 20% royalty share.")
    derivative_hash = register_insight(
        creator_wallet=creator_wallet,
        insight_data=derivative_data,
        price_usd=derivative_price,
        license_type=license_type,
        direct_parents=splits
    )
    
    print(f"\n[SUCCESS] Insight registered!")
    print(f"  Hash: {derivative_hash}")
    print(f"  Price: ${derivative_price:.2f} USD")
    print(f"  License: {license_type}")
    print(f"  Royalty Model: 80% to Creator ({creator_wallet}), 20% to Parent ({parent_wallet})")

    # Step 2: Buyer requests data -> Intercepted with official x402 JSON format
    print("\n--------------------------------------------------------------------------------")
    print("STEP 2: Requesting Locked Insight & Intercepting x402 Payment Required")
    print("--------------------------------------------------------------------------------")
    
    buyer_wallet = "0xBuyerY"
    print(f"Buyer ({buyer_wallet}) requests content for insight hash: {derivative_hash}")
    
    # Request triggers the simulation of x402 response
    request_insight(buyer_wallet=buyer_wallet, insight_hash=derivative_hash)

    # Step 3: Payment simulated -> Logs show exact fee splitting -> Data successfully revealed
    print("--------------------------------------------------------------------------------")
    print("STEP 3: Simulating Settlement, Distributing Royalties & Releasing Content")
    print("--------------------------------------------------------------------------------")
    
    # Simulate a transaction signature generated by the network matching the x402 response
    tx_sig = "0x3f5c9e2b17f8a910bc4d8e57656d78a901bc772421df89c56b78d910ebf19a0a"
    
    unlocked_payload = verify_and_release(transaction_signature=tx_sig, insight_hash=derivative_hash)
    
    print("\n[SUCCESS] Decoupled Content Payload Decrypted & Released:")
    print(f"\"\"\"\n{unlocked_payload}\n\"\"\"")
    print("================================================================================\n")

if __name__ == "__main__":
    run_hackathon_demo()
