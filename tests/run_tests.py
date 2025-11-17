#!/usr/bin/env python3
"""
Comprehensive component verification script.
Refactored/renamed by: Ali Haider (Roll No: 22i-0936)
Includes the same test cases as the original verify_components.py.
"""

import sys
import os

# Ensure app/ is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'app'))


def test_aes():
    print("\n[*] Testing AES-128-CBC encryption...")
    try:
        from crypto import aes

        key = aes.generate_aes_key()
        plaintext = "Hello, SecureChat!"

        iv, ct = aes.aes_encrypt(key, plaintext)
        dec = aes.aes_decrypt(key, iv, ct)

        assert dec.decode() == plaintext
        print("[+] AES test passed")
        return True
    except Exception as e:
        print(f"[!] AES test failed: {e}")
        return False


def test_dh():
    print("\n[*] Testing DH key exchange...")
    try:
        from crypto import dh

        a = dh.generate_dh_private()
        A = dh.compute_dh_public(dh.DH_G, dh.DH_P, a)

        b = dh.generate_dh_private()
        B = dh.compute_dh_public(dh.DH_G, dh.DH_P, b)

        Ks1 = dh.compute_dh_shared_secret(B, a, dh.DH_P)
        Ks2 = dh.compute_dh_shared_secret(A, b, dh.DH_P)

        assert Ks1 == Ks2
        k1 = dh.derive_session_key(Ks1)
        k2 = dh.derive_session_key(Ks2)
        assert k1 == k2 and len(k1) == 16
        print("[+] DH test passed")
        return True
    except Exception as e:
        print(f"[!] DH test failed: {e}")
        import traceback; traceback.print_exc()
        return False


def test_signing():
    print("\n[*] Testing RSA signing...")
    try:
        from crypto import sign, pki

        priv = pki.generate_key_pair()
        pub = priv.public_key()
        data = b"Test signing"
        sig = sign.sign_data(priv, data)
        assert sign.verify_signature(pub, data, sig)
        assert not sign.verify_signature(pub, b"tampered", sig)
        print("[+] RSA signing test passed")
        return True
    except Exception as e:
        print(f"[!] RSA signing test failed: {e}")
        import traceback; traceback.print_exc()
        return False


def test_certificates():
    print("\n[*] Testing certificate operations...")
    try:
        from crypto import pki

        ca_cert_path = "certs/ca_cert.pem"
        server_cert_path = "certs/server_cert.pem"

        if not os.path.exists(ca_cert_path):
            print("[!] CA certificate not found. Run: python scripts/create_ca.py")
            return False
        if not os.path.exists(server_cert_path):
            print("[!] Server certificate not found. Run: python scripts/issue_cert.py server localhost")
            return False

        ca = pki.load_ca_certificate(ca_cert_path)
        sv = pki.load_certificate(server_cert_path)
        valid = pki.verify_certificate(sv, ca)
        if not valid:
            print("[!] Server cert verification failed")
            return False
        print("[+] Certificate test passed")
        return True
    except Exception as e:
        print(f"[!] Certificate test failed: {e}")
        import traceback; traceback.print_exc()
        return False


def test_protocol():
    print("\n[*] Testing protocol messages...")
    try:
        from common import iface as protocol, helpers as utils

        nonce = utils.make_nonce()
        hello = protocol.hello_message("cert_pem", nonce)
        assert hello['type'] == 'hello'
        dhc = protocol.dh_client_message(2, 23, 5)
        assert dhc['type'] == 'dh_client'
        dhs = protocol.dh_server_message(8)
        assert dhs['B'] == 8
        print('[+] Protocol message tests passed')
        return True
    except Exception as e:
        print(f"[!] Protocol test failed: {e}")
        import traceback; traceback.print_exc()
        return False


def test_database():
    print("\n[*] Testing database connection...")
    try:
        from storage import db
        database = db.initialize_database()
        if not database:
            print('[!] DB init failed')
            return False
        print('[+] Database initialized')
        database.disconnect()
        return True
    except Exception as e:
        print(f"[!] Database test failed: {e}")
        return False


def main():
    print('='*60)
    print('SecureChat Component Verification (run_tests.py)')
    print('='*60)
    tests = [
        ("AES", test_aes),
        ("DH", test_dh),
        ("RSA", test_signing),
        ("Protocol", test_protocol),
        ("Certificates", test_certificates),
        ("Database", test_database),
    ]

    results = []
    for name, fn in tests:
        try:
            ok = fn()
            results.append((name, ok))
        except Exception as e:
            print(f"[!] Unexpected error in {name}: {e}")
            results.append((name, False))

    print('\n' + '='*60)
    print('Summary')
    print('='*60)
    passed = sum(1 for _, r in results if r)
    for name, r in results:
        print(("[PASS]" if r else "[FAIL]"), name)
    print(f"\n{passed}/{len(results)} tests passed")

if __name__ == '__main__':
    main()
