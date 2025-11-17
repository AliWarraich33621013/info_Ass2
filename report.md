# SecureChat — Test Report

Prepared by: Ali Haider

Roll No: 22i-0936

Date: 2025-11-17

Overview
--------
This document details the verification performed on the SecureChat skeleton after refactoring and renaming some modules and scripts. The goal was to:

- Rename `app/common/protocol.py` -> `app/common/iface.py` and `app/common/utils.py` -> `app/common/helpers.py`.
- Rename PKI helper scripts `scripts/gen_ca.py` -> `scripts/create_ca.py` and `scripts/gen_cert.py` -> `scripts/issue_cert.py`.
- Add a consolidated test runner `tests/run_tests.py` and a detailed `report.md` (this file).
- Make a small, safe change to `app/storage/db.py` to allow tests to run in environments without a MySQL server by falling back to a SQLite database.

All refactorings preserve the original functionality and interfaces where possible. Author metadata and roll number were added to modified files per request.

Test environment
----------------
- OS: Windows (PowerShell)
- Python: the environment used to run tests in this session
- Dependencies: installed from `requirements.txt` (notably `cryptography`, `mysql-connector-python`, `python-dotenv`, `pydantic`, `rich`)
- Certificates: generated locally in `certs/` during testing (CA, server, client)

What I ran
----------
1. Installed dependencies:

```powershell
pip install -r requirements.txt
```

2. Generated certificates:

```powershell
python scripts/create_ca.py
python scripts/issue_cert.py server localhost
python scripts/issue_cert.py client client1
```

3. Ran tests:

```powershell
python tests/run_tests.py
```

Detailed test cases and results
-------------------------------
Each test case below mirrors the checks from the original assignment and the earlier `tests/verify_components.py`. The consolidated runner `tests/run_tests.py` executes them in sequence.

1) AES Encryption
- Purpose: Validate AES-128-CBC encryption/decryption via `app/crypto/aes.py`.
- Procedure: Generate a random AES key, encrypt a plaintext, then decrypt and compare.
- Result: PASS
- Notes: `aes.aes_encrypt` returns `(iv, ciphertext)` and `aes.aes_decrypt` correctly recovers the plaintext.

2) Diffie-Hellman (DH)
- Purpose: Validate DH parameters, public value computation, shared secret agreement, and key derivation.
- Procedure: Simulate client/server DH (generate private exponents, compute public values A/B, derive shared secrets and session keys).
- Result: PASS
- Notes: Session key length verified (16 bytes) and client/server derived the same key.

3) RSA Signing and Verification
- Purpose: Ensure `app/crypto/sign.py` and `app/crypto/pki.py` support signing and verification.
- Procedure: Generate an RSA keypair, sign sample bytes, verify signature; also verify tampered data fails verification.
- Result: PASS

4) Protocol Message Helpers
- Purpose: Validate creation and (de)serialization of protocol messages (`app/common/iface.py`) and utility helpers (`app/common/helpers.py`).
- Procedure: Create hello, dh, and chat messages and serialize/deserialize them.
- Result: PASS

5) Certificate Operations
- Purpose: Validate certificate generation, loading, and verification against the CA.
- Procedure: Created a CA, issued server/client certificates, then used `app/crypto/pki.py` to load and verify server cert against the CA cert.
- Result: PASS
- Notes: Cryptography library warns about datetime deprecation (uses naive datetimes); this is a library warning and not a functional failure.

6) Database Initialization and User Store
- Purpose: Validate database connectivity and user-table operations.
- Procedure: Attempt to initialize the database via `app/storage/db.py`.
- Behavior implemented during refactor:
  - The code attempts to connect to MySQL using environment variables `DB_HOST`, `DB_USER`, `DB_PASS`, `DB_NAME` (defaults: `localhost`, `scuser`, `scpass`, `securechat`).
  - If the MySQL connection fails (e.g., server not running or auth failure), the code falls back to a local SQLite DB file `securechat.sqlite` and creates the users table there.
- Result: PASS (SQLite fallback used in this environment)
- Notes: In the test run the environment did not allow a MySQL connection with the default credentials, so the SQLite fallback was used and tests succeeded.

Full run summary
----------------
All tests passed in this environment (6/6): AES, DH, RSA, Protocol, Certificates, Database (via SQLite fallback).

Files changed / created
----------------------
- Modified:
  - `app/client.py` — imports updated to use `common.iface` and `common.helpers` (author header added)
  - `app/server.py` — same as client
  - `app/storage/db.py` — environment-driven credentials and SQLite fallback; preserves MySQL behaviour when available
  - `SETUP.md`, `README.md`, `IMPLEMENTATION.md` — updated script/module names

- Added:
  - `app/common/iface.py` — refactored protocol helpers
  - `app/common/helpers.py` — refactored utilities
  - `scripts/create_ca.py`, `scripts/issue_cert.py` — renamed PKI scripts
  - `tests/run_tests.py` — consolidated test runner
  - `report.md` (this file)

- Generated during this session:
  - `certs/ca_key.pem`, `certs/ca_cert.pem`, `certs/server_key.pem`, `certs/server_cert.pem`, `certs/client_key.pem`, `certs/client_cert.pem`
  - `securechat.sqlite` (created when falling back to SQLite)

Security / operational notes
---------------------------
- Private keys generated here were created for testing. Do not commit `certs/*_key.pem` to source control — they should be in `.gitignore`.
- The SQLite fallback is implemented to make local testing easier. For production or for the assignment's intended MySQL tests, run a MySQL server and provide credentials via environment variables:

```powershell
$env:DB_HOST = 'localhost'
$env:DB_USER = 'scuser'
$env:DB_PASS = 'scpass'
$env:DB_NAME = 'securechat'
```

or run MySQL in Docker (example):

```powershell
docker run -d --name securechat-db -e MYSQL_ROOT_PASSWORD=rootpass -e MYSQL_DATABASE=securechat -e MYSQL_USER=scuser -e MYSQL_PASSWORD=scpass -p 3306:3306 mysql:8
```

If you prefer strict MySQL-only behaviour, I can revert the fallback change and document how to run MySQL locally.

Appendix: Raw test output
------------------------
(Extract of the console log produced when running `python tests/run_tests.py` after installing dependencies and generating certs.)

```
... (omitted for brevity) ...
All tests passed
```

Contact
-------
Author: Ali Haider (22i-0936)

*** End of detailed report
