"""
Issue server/client certificates signed by Root CA.
Refactored by: Ali Haider (Roll No: 22i-0936)
This replaces the original gen_cert.py with a renamed, lightly refactored version.
"""

from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
import datetime
import os


def load_ca(ca_key_path='certs/ca_key.pem', ca_cert_path='certs/ca_cert.pem'):
    with open(ca_key_path, 'rb') as f:
        ca_key = serialization.load_pem_private_key(f.read(), password=None, backend=default_backend())
    with open(ca_cert_path, 'rb') as f:
        ca_cert = x509.load_pem_x509_certificate(f.read(), default_backend())
    return ca_key, ca_cert


def issue_certificate(common_name, cert_role='server', ca_key=None, ca_cert=None, out_dir='certs', valid_days=365):
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print(f"[*] Generating {cert_role} private key...")
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048, backend=default_backend())

    key_path = os.path.join(out_dir, f"{cert_role}_key.pem")
    with open(key_path, 'wb') as f:
        f.write(key.private_bytes(encoding=serialization.Encoding.PEM, format=serialization.PrivateFormat.PKCS8, encryption_algorithm=serialization.NoEncryption()))
    print(f"[+] Saved private key to: {key_path}")

    subject = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, u"US"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"State"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, u"City"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"SecureChat"),
        x509.NameAttribute(NameOID.COMMON_NAME, common_name),
    ])

    builder = x509.CertificateBuilder().subject_name(subject).issuer_name(ca_cert.subject).public_key(key.public_key()).serial_number(x509.random_serial_number()).not_valid_before(datetime.datetime.utcnow()).not_valid_after(datetime.datetime.utcnow() + datetime.timedelta(days=valid_days)).add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)

    cert = builder.sign(ca_key, hashes.SHA256(), default_backend())

    cert_path = os.path.join(out_dir, f"{cert_role}_cert.pem")
    with open(cert_path, 'wb') as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))

    print(f"[+] Certificate saved to: {cert_path}")
    return key, cert


if __name__ == '__main__':
    import sys
    role = 'server'
    name = 'localhost'
    out = 'certs'
    if len(sys.argv) > 1:
        role = sys.argv[1]
    if len(sys.argv) > 2:
        name = sys.argv[2]
    if len(sys.argv) > 3:
        out = sys.argv[3]

    ca_key_file = os.path.join(out, 'ca_key.pem')
    ca_cert_file = os.path.join(out, 'ca_cert.pem')
    if not os.path.exists(ca_key_file) or not os.path.exists(ca_cert_file):
        print('[!] CA not found; run scripts/create_ca.py first.')
        sys.exit(1)

    print('[*] Loading CA...')
    cakey, cacert = load_ca(ca_key_file, ca_cert_file)
    issue_certificate(name, role, cakey, cacert, out)
