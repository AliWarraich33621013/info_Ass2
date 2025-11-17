"""
Create Root CA (RSA + self-signed X.509) — refactored copy.
Author: Ali Haider (Roll No: 22i-0936)
This is a renamed/refactored version of the original gen_ca.py.
"""

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import datetime
import os


def create_root_ca(ca_name="SecureChat Root CA", out_dir="certs"):
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print("[*] Generating CA private key (2048-bit RSA)...")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048, backend=default_backend())

    key_path = os.path.join(out_dir, "ca_key.pem")
    with open(key_path, 'wb') as f:
        f.write(key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption()
        ))
    print(f"[+] CA private key saved to: {key_path}")

    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, u"US"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"State"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, u"City"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"SecureChat"),
        x509.NameAttribute(NameOID.COMMON_NAME, ca_name),
    ])

    print("[*] Creating self-signed CA certificate...")
    cert = x509.CertificateBuilder().subject_name(subject).issuer_name(issuer).public_key(
        key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(
        datetime.datetime.utcnow()).not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=3650)
    ).add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True).sign(key, hashes.SHA256(), default_backend())

    cert_path = os.path.join(out_dir, "ca_cert.pem")
    with open(cert_path, 'wb') as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    print(f"[+] CA certificate saved to: {cert_path}")

    return key, cert


if __name__ == '__main__':
    import sys
    name = "SecureChat Root CA"
    out = "certs"
    if len(sys.argv) > 1:
        name = sys.argv[1]
    if len(sys.argv) > 2:
        out = sys.argv[2]

    print("="*60)
    print("SecureChat CA Creator")
    print("="*60)
    create_root_ca(name, out)
    print("\n[!] Keep ca_key.pem private and do not commit it.")
