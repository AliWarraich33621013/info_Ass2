# SecureChat — Test Case Report

Author: Ali Haider (22i-0936)
Date: 2025-11-17

This document lists the individual test cases executed by `tests/run_tests.py` with setup, steps, expected results, and actual outcomes from the run in this environment.

1) AES-128-CBC Encryption
- Setup: `app/crypto/aes.py` present and `cryptography` installed.
- Steps:
  1. Generate AES key via `generate_aes_key()`.
  2. Encrypt plaintext `"Hello, SecureChat!"` using `aes_encrypt`.
  3. Decrypt using `aes_decrypt` and compare to original plaintext.
- Expected: Decrypted plaintext equals original.
- Actual: PASS

2) Diffie-Hellman Key Exchange
- Setup: `app/crypto/dh.py` available.
- Steps:
  1. Generate `a` and `b` private values.
  2. Compute A = g^a mod p and B = g^b mod p.
  3. Compute shared secrets and derive session keys.
- Expected: Shared secrets match; derived 16-byte keys match.
- Actual: PASS

3) RSA Signing
- Setup: `app/crypto/sign.py` and `app/crypto/pki.py` available.
- Steps:
  1. Generate RSA keypair via pki helper.
  2. Sign sample bytes and verify signature.
  3. Verify that tampered data fails verification.
- Expected: Signature verification passes for original data and fails for tampered data.
- Actual: PASS

4) Protocol Messages
- Setup: `app/common/iface.py` and `app/common/helpers.py` loaded.
- Steps:
  1. Create hello, dh_client/dh_server, and chat messages.
  2. Serialize and deserialize messages.
- Expected: Message fields preserved through (de)serialization.
- Actual: PASS

5) Certificates
- Setup: CA and server/client certs generated in `certs/`.
- Steps:
  1. Generate CA (create_ca.py) and entity certs (issue_cert.py).
  2. Load certificates using `app/crypto/pki.py` and verify server cert against CA.
- Expected: Verification returns success.
- Actual: PASS

6) Database Initialization / User Store
- Setup: No running MySQL server required; fallback to SQLite implemented.
- Steps:
  1. Call `initialize_database()`.
  2. If MySQL available and credentials valid, use MySQL, else fall back to SQLite.
  3. Ensure users table is created.
- Expected: Manager returned and users table created.
- Actual: PASS (SQLite fallback used in this environment)

Notes
- The SQLite fallback is intended for easier development and automated tests. For coursework grading that requires MySQL, run a MySQL instance (or Docker container) and ensure environment variables match.

Raw console output for the run is saved by the tester and summarized in `report.md`.
