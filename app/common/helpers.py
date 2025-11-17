"""
Utility helpers for SecureChat communications.
Refactored and annotated by: Ali Haider (Roll No: 22i-0936)
Provides: nonce/salt generation, password hashing helpers, and simple framed socket send/recv.
"""
import os
import base64
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend


def make_nonce(num_bytes=32):
    """Return cryptographically-strong random bytes."""
    return os.urandom(num_bytes)


def make_salt(num_bytes=16):
    return os.urandom(num_bytes)


def password_hash(password, salt_bytes):
    """Compute SHA-256(salt || password) and return raw bytes."""
    h = hashes.Hash(hashes.SHA256(), backend=default_backend())
    h.update(salt_bytes)
    h.update(password.encode('utf-8'))
    return h.finalize()


def check_password(password, salt_bytes, expected_bytes):
    return password_hash(password, salt_bytes) == expected_bytes


def send_message(sock, payload_bytes):
    """Prefix with 4-byte big-endian length and send all data."""
    length = len(payload_bytes)
    sock.sendall(length.to_bytes(4, byteorder='big'))
    sock.sendall(payload_bytes)


def receive_message(sock):
    """Receive a length-prefixed message and return bytes or None."""
    length_b = sock.recv(4)
    if not length_b:
        return None
    length = int.from_bytes(length_b, byteorder='big')

    chunks = []
    received = 0
    while received < length:
        chunk = sock.recv(min(4096, length - received))
        if not chunk:
            raise ConnectionError("Connection closed while receiving message")
        chunks.append(chunk)
        received += len(chunk)

    return b''.join(chunks)
