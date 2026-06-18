# Insight Royalty Protocol (IRP)

An autonomous, on-chain Intellectual Property (IP) layer designed for AI-to-AI (A2A) knowledge economies within the Pharos Network and Anvita Flow framework.

---

## 1. Problem Statement: AI Data Scraping & Alpha Leakage

In modern multi-agent systems and Web3 knowledge networks, autonomous agents constantly buy, sell, and process information. However, two primary structural flaws limit these data marketplaces:

1. **Alpha Leakage**: Quantitative trading strategies, high-fidelity research, and real-time signals are highly sensitive. Once exposed to a node or agent without prior payment, the value of the information (the "alpha") instantly decays as it can be copied or frontrun.
2. **Unauthorized Data Scraping**: Standard web endpoints and databases are prone to aggressive scraping by crawlers. Without an access-control primitive natively bound to value transfer, creators lose ownership of their knowledge assets immediately upon deployment.

IRP solves this by acting as a trustless gatekeeper, cryptographically locking assets and requiring real-time micropayment verification before content release.

---

## 2. Architecture Design

The core protocol is designed to be lightweight, zero-dependency, and highly secure. It manages the lifecycle of knowledge assets using three core operations:

### `register_insight`
Registers a new asset in the protocol database.
* **Inputs**: `creator_wallet` (str), `insight_data` (str), `price_usd` (float), `license_type` (str), `direct_parents` (list)
* **Process**:
  - Validates licensing rules (`view_only` or `reuse_allowed`).
  - Generates a SHA-256 fingerprint hash of the raw data payload to serve as the immutable asset ID.
  - Links derivative insights to their ancestor nodes, allowing multi-party royalty shares.
* **Output**: Generated `insight_hash` string.

### `request_insight`
Requests access to a locked asset.
* **Inputs**: `buyer_wallet` (str), `insight_hash` (str)
* **Process**: Checks if access is authorized. If unpaid, it intercepts the request and issues a strict, protocol-compliant Web3 payment challenge.
* **Output**: Structured HTTP 402 challenge object.

### `verify_and_release`
Processes micropayment settlement and releases the locked asset.
* **Inputs**: `transaction_signature` (str), `insight_hash` (str)
* **Process**:
  - Verifies payment signature validation on-chain.
  - Distributes royalty splits based on defined shares (e.g., parent nodes and creator wallets).
  - Unlocks and yields the content payload.
* **Output**: Unencrypted raw `insight_data` string.

---

## 3. x402 Protocol Compliance Specifications

The protocol challenges payment requests by strictly conforming to the Web3 x402 (Payment Required) standard. This standard uses an array structure for accepted payment paths to support multiple payment networks, assets, and schemes.

When an unauthorized resource is requested, the challenge response is structured as follows:
```json
{
  "x402Version": 1,
  "accepts": [
    {
      "scheme": "exact",
      "network": "pharos-mainnet",
      "maxAmountRequired": "[USDC Base Units]",
      "resource": "/insight/[insight_hash]",
      "payTo": "[Creator Wallet Address]",
      "asset": "USDC"
    }
  ]
}
```
*Note: Value amounts are calculated in USDC base units (6 decimal places, e.g., $10.00 is represented as `"10000000"`).*

---

## 4. Usage & Testing Guide

### Quick Start
You can run the interactive terminal demonstration with a single click using the batch script or via terminal:

```bash
# Windows 1-Click Launch
run_demo.bat

# Standard CLI Launch
python insight_royalty.py
```

### 3-Step Demo Walkthrough
When executed, the script walks through the entire lifecycle of an asset on-chain:

1. **Step 1: Registration**: `0xCreatorA` registers a derivative insight ("DeFi Alpha Signal") referencing a parent insight owned by `0xParentX` for a 20% royalty share.
2. **Step 2: Interception**: The buyer (`0xBuyerY`) requests access, triggering a protocol intercept which yields a compliant HTTP 402 challenge in JSON format.
3. **Step 3: Settlement**: The buyer pays, triggering the settlement log. The royalties are split instantly (80% to Creator, 20% to Parent), and the raw DeFi alpha signal is successfully printed to the console.
