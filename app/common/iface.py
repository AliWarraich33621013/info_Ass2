"""
Interface helpers for SecureChat protocol messages.
Modified and refactored by: Ali Haider (Roll No: 22i-0936)
Purpose: Provide message creation, (de)serialization and encryption wrappers.
"""
import json
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


def hello_message(cert_pem, nonce_bytes):
    """Compose a client hello payload."""
    return {
        "type": "hello",
        "client_cert": cert_pem,
        "nonce": base64.b64encode(nonce_bytes).decode('utf-8')
    }


def server_hello_message(cert_pem, nonce_bytes):
    """Compose a server hello payload."""
    return {
        "type": "server_hello",
        "server_cert": cert_pem,
        "nonce": base64.b64encode(nonce_bytes).decode('utf-8')
    }


def register_message(email, username, password, salt_bytes):
    """Build registration message. Password is hashed here.

    Uses: SHA256(salt || password)
    Returns base64-encoded hash and salt for transport.
    """
    digest = hashes.Hash(hashes.SHA256(), backend=default_backend())
    digest.update(salt_bytes)
    digest.update(password.encode('utf-8'))
    pwd = digest.finalize()

    return {
        "type": "register",
        "email": email,
        "username": username,
        "pwd": base64.b64encode(pwd).decode('utf-8'),
        "salt": base64.b64encode(salt_bytes).decode('utf-8')
    }


def login_message(email, password, salt_bytes, nonce_bytes):
    """Build login message with nonce for freshness."""
    digest = hashes.Hash(hashes.SHA256(), backend=default_backend())
    digest.update(salt_bytes)
    digest.update(password.encode('utf-8'))
    pwd = digest.finalize()

    return {
        "type": "login",
        "email": email,
        "pwd": base64.b64encode(pwd).decode('utf-8'),
        "nonce": base64.b64encode(nonce_bytes).decode('utf-8')
    }


def dh_client_message(g, p, A):
    return {"type": "dh_client", "g": g, "p": p, "A": A}


def dh_server_message(B):
    return {"type": "dh_server", "B": B}


def chat_message(seqno, ts_ms, ct_b64, sig_b64):
    return {"type": "msg", "seqno": seqno, "ts": ts_ms, "ct": ct_b64, "sig": sig_b64}


def receipt_message(peer, first_seq, last_seq, transcript_hash_hex, sig_b64):
    return {
        "type": "receipt",
        "peer": peer,
        "first_seq": first_seq,
        "last_seq": last_seq,
        "transcript_sha256": transcript_hash_hex,
        "sig": sig_b64
    }


def response_message(status, message, data=None):
    resp = {"type": "response", "status": status, "message": message}
    if data is not None:
        resp["data"] = data
    return resp


def to_bytes(message_dict):
    """Serialize message dict to compact JSON bytes."""
    return json.dumps(message_dict, separators=(",", ":")).encode('utf-8')


def from_bytes(message_bytes):
    """Deserialize JSON bytes back to dict."""
    return json.loads(message_bytes.decode('utf-8'))


def encrypt_payload(message_dict, aes_key, aes_mod):
    """Encrypt a message dict using provided AES module.

    Returns a small wrapper with iv and ciphertext encoded in base64.
    """
    plaintext = to_bytes(message_dict)
    iv, ct = aes_mod.aes_encrypt(aes_key, plaintext)
    return {
        "encrypted": True,
        "iv": base64.b64encode(iv).decode('utf-8'),
        "ciphertext": base64.b64encode(ct).decode('utf-8')
    }


def decrypt_payload(enc_dict, aes_key, aes_mod):
    iv = base64.b64decode(enc_dict['iv'])
    ct = base64.b64decode(enc_dict['ciphertext'])
    pt = aes_mod.aes_decrypt(aes_key, iv, ct)
    return from_bytes(pt)
