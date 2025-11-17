# SecureChat – Assignment #2 (CS-3002 Information Security, Fall 2025)

This repository is the **official code skeleton** for your Assignment #2.  
You will build a **console-based, PKI-enabled Secure Chat System** in **Python**, demonstrating how cryptographic primitives combine to achieve:

**Confidentiality, Integrity, Authenticity, and Non-Repudiation (CIANR)**.

---

## ✅ Implementation Status

**All core components have been implemented!**

The system includes:

- ✅ Complete PKI infrastructure with self-signed CA
- ✅ Certificate generation and validation
- ✅ User registration and login with salted password hashing
- ✅ Diffie-Hellman key exchange
- ✅ AES-128-CBC encryption with PKCS#7 padding
- ✅ RSA-SHA256 digital signatures
- ✅ Encrypted chat with sequence numbers and timestamps
- ✅ Append-only transcript logs
- ✅ Session receipts for non-repudiation

**See [SETUP.md](SETUP.md) for detailed setup and usage instructions.**

## 🚀 Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate CA and certificates
python scripts/create_ca.py
python scripts/issue_cert.py server localhost
python scripts/issue_cert.py client client1

# 3. Ensure MySQL is running (update credentials in app/storage/db.py if needed)

# 4. Start server
python app/server.py

# 5. In another terminal, start client
python app/client.py
```

---

## 🧩 Overview

You are provided only with the **project skeleton and file hierarchy**.  
Each file contains docstrings and `TODO` markers describing what to implement.

Your task is to:

- Implement the **application-layer protocol**.
- Integrate cryptographic primitives correctly to satisfy the assignment spec.
- Produce evidence of security properties via Wireshark, replay/tamper tests, and signed session receipts.

## 🏗️ Folder Structure

```
securechat-skeleton/
├─ app/
│  ├─ client.py              # Client workflow (plain TCP, no TLS)
│  ├─ server.py              # Server workflow (plain TCP, no TLS)
│  ├─ crypto/
│  │  ├─ aes.py              # AES-128(ECB)+PKCS#7 (use cryptography lib)
│  │  ├─ dh.py               # Classic DH helpers + key derivation
│  │  ├─ pki.py              # X.509 validation (CA signature, validity, CN)
│  │  └─ sign.py             # RSA SHA-256 sign/verify (PKCS#1 v1.5)
│  ├─ common/
│  │  ├─ iface.py            # Message helpers (hello/login/msg/receipt)
│  │  └─ helpers.py          # Utility functions (nonce/salt, framed I/O)
│  └─ storage/
│     ├─ db.py               # MySQL user store (salted SHA-256 passwords)
│     └─ transcript.py       # Append-only transcript + transcript hash
├─ scripts/
│  ├─ create_ca.py           # Create Root CA (RSA + self-signed X.509)
│  └─ issue_cert.py          # Issue client/server certs signed by Root CA
├─ tests/manual/NOTES.md     # Manual testing + Wireshark evidence checklist
├─ certs/.keep               # Local certs/keys (gitignored)
├─ transcripts/.keep         # Session logs (gitignored)
├─ .env.example              # Sample configuration (no secrets)
├─ .gitignore                # Ignore secrets, binaries, logs, and certs
├─ requirements.txt          # Minimal dependencies
└─ .github/workflows/ci.yml  # Compile-only sanity check (no execution)
```

## ⚙️ Setup Instructions

## 🧪 Running Tests

The repository includes a consolidated test runner `tests/run_tests.py` which exercises the crypto primitives, protocol helpers, certificate loading, and database initialization.

- The test runner will attempt to connect to MySQL using environment variables `DB_HOST`, `DB_USER`, `DB_PASS`, `DB_NAME` (defaults: `localhost`, `scuser`, `scpass`, `securechat`).
- If MySQL is not available or the credentials fail, the database layer falls back to a local SQLite DB file `securechat.sqlite` to allow tests to complete in development environments.

To run the tests:

```powershell
pip install -r requirements.txt
python scripts/create_ca.py
python scripts/issue_cert.py server localhost
python scripts/issue_cert.py client client1
python tests/run_tests.py
```

If you want strict MySQL-only behaviour (no SQLite fallback), run a MySQL server (or Docker container) with appropriate credentials and set `DB_USER`/`DB_PASS` accordingly.

## ⚙️ Setup Instructions

1. **Fork this repository** to your own GitHub account(using official nu email).  
   All development and commits must be performed in your fork.

2. **Set up environment**:

   ```bash
   python3 -m venv .venv && source .venv/bin/activate
   pip install -r requirements.txt
   cp .env.example .env
   ```

3. **Initialize MySQL** (recommended via Docker):

   ```bash
   docker run -d --name securechat-db        -e MYSQL_ROOT_PASSWORD=rootpass        -e MYSQL_DATABASE=securechat        -e MYSQL_USER=scuser        -e MYSQL_PASSWORD=scpass        -p 3306:3306 mysql:8
   ```

4. **Create tables**:

   ```bash
   python -m app.storage.db --init
   ```

5. **Generate certificates** (after implementing the scripts):

   ```bash
   python scripts/create_ca.py --name "FAST-NU Root CA"
   python scripts/issue_cert.py --cn server.local --out certs/server
   python scripts/issue_cert.py --cn client.local --out certs/client
   ```

6. **Run components** (after implementation):
   ```bash
   python -m app.server
   # in another terminal:
   python -m app.client
   ```

## 🚫 Important Rules

- **Do not use TLS/SSL or any secure-channel abstraction**  
  (e.g., `ssl`, HTTPS, WSS, OpenSSL socket wrappers).  
  All crypto operations must occur **explicitly** at the application layer.

- You are **not required** to implement AES, RSA, or DH math, Use any of the available libraries.
- Do **not commit secrets** (certs, private keys, salts, `.env` values).
- Your commits must reflect progressive development — at least **10 meaningful commits**.

## 🧾 Deliverables

When submitting on Google Classroom (GCR):

1. A ZIP of your **GitHub fork** (repository).
2. MySQL schema dump and a few sample records.
3. Updated **README.md** explaining setup, usage, and test outputs.
4. `RollNumber-FullName-Report-A02.docx`
5. `RollNumber-FullName-TestReport-A02.docx`

## 🧪 Test Evidence Checklist

✔ Wireshark capture (encrypted payloads only)  
✔ Invalid/self-signed cert rejected (`BAD_CERT`)  
✔ Tamper test → signature verification fails (`SIG_FAIL`)  
✔ Replay test → rejected by seqno (`REPLAY`)  
✔ Non-repudiation → exported transcript + signed SessionReceipt verified offline
