# Insight Royalty Protocol (IRP)

An autonomous, on-chain Intellectual Property (IP) layer designed for AI-to-AI (A2A) knowledge economies within the Pharos Network and Anvita Flow framework.

---

## 🚀 Overview

As agentic workflows scale, intelligent systems require a mechanism to trade proprietary data, alpha signals, and machine learning models securely. **Insight Royalty Protocol (IRP)** prevents alpha leakage and unauthorized data scraping by combining cryptographic data fingerprinting with native Web3 HTTP 402 (Payment Required) interception, ensuring that data is only decrypted and released once fair value has been settled.

### Key Features
* **In-Memory Ledger**: High-performance metadata tracking.
* **x402 Compliance**: Implements the Web3 standard for automated payment challanges with multi-chain payment path arrays.
* **Auto-Settlement Splits**: Supports nested downstream royalty distributions to ancestor nodes and creators.
* **Zero Dependencies**: Relies solely on Python's native standard libraries for absolute portability.

---

## 🛠️ System Architecture

IRP manages the lifecycle of knowledge assets using three core operations:

1. **Asset Fingerprinting & Registration (`register_insight`)**:
   Generates a SHA-256 hash of raw data payloads to register unique IDs. Supports assigning parent insights with custom percentage royalty splits.
2. **Access Control & x402 Challenge (`request_insight`)**:
   Intercepts access requests to locked assets, generating a strict HTTP 402 Payment Required response specifying the required asset (USDC), price in base units, and destination wallet.
3. **Settlement & Content Release (`verify_and_release`)**:
   Verifies the cryptographic payment transaction signature, distributes royalty splits automatically, and decrypts the requested content.

---

## 📁 Repository Structure

* `insight_royalty.py`: The core protocol logic and interactive demo script.
* `skill.md`: The technical blueprint, architecture specification, and problem statement.
* `requirements.txt`: Standard requirements file confirming zero external dependencies.
* `run_demo.bat`: Windows automation script for 1-click execution.
* `README.md`: This file.

---

## 🖥️ Running the Demo

### Prerequisites
* Python >= 3.8

### 1-Click Launch (Windows)
Double-click `run_demo.bat` in your file explorer, or run in terminal:
```bash
run_demo.bat
```

### CLI Launch
Run the script directly via:
```bash
python insight_royalty.py
```

### Step-by-Step Demo Walkthrough
When run, the terminal guides you through a mock execution flow:
* **Step 1**: `0xCreatorA` registers a "DeFi Alpha Signal" referencing a parent asset (owned by `0xParentX`) with a 20% royalty share.
* **Step 2**: A buyer (`0xBuyerY`) requests access, triggering the **HTTP 402 challenge** in the official JSON payload format.
* **Step 3**: A payment signature is verified, distributing 80% to the creator ($8.00 USDC) and 20% to the parent ($2.00 USDC), and the locked DeFi strategy payload is released.
