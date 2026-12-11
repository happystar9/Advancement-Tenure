import time

import pytest
from authlib.jose import JsonWebKey, jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa

from app.errors import HttpError
from app.lib.auth.oidc import decode_access_token

ISSUER = "https://idp.example.edu"
AUDIENCE = "faculty-reviews"
PRIVATE_KEY = rsa.generate_private_key(public_exponent=65537, key_size=2048)
PRIVATE_PEM = PRIVATE_KEY.private_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PrivateFormat.PKCS8,
    encryption_algorithm=serialization.NoEncryption(),
)
PUBLIC_PEM = PRIVATE_KEY.public_key().public_bytes(
    encoding=serialization.Encoding.PEM,
    format=serialization.PublicFormat.SubjectPublicKeyInfo,
)
JWK = JsonWebKey.import_key(PUBLIC_PEM, {"kty": "RSA", "kid": "test-key"}).as_dict()
JWKS = {"keys": [JWK]}


def make_token(**claims):
    now = int(time.time())
    payload = {
        "iss": ISSUER,
        "aud": AUDIENCE,
        "exp": now + 3600,
        "iat": now,
        "email": "ada@college.edu",
        **claims,
    }
    token = jwt.encode({"alg": "RS256", "kid": "test-key"}, payload, PRIVATE_PEM)

    return token.decode("utf-8") if isinstance(token, bytes) else token


def decode(token):
    return decode_access_token(token, jwks=JWKS, issuer=ISSUER, audience=AUDIENCE)


def test_valid_token_returns_claims():
    claims = decode(make_token())

    assert claims["email"] == "ada@college.edu"
    assert claims["iss"] == ISSUER


def test_missing_token_is_unauthorized():
    with pytest.raises(HttpError) as error:
        decode("")

    assert error.value.status_code == 401


def test_expired_token_is_unauthorized():
    with pytest.raises(HttpError) as error:
        decode(make_token(exp=int(time.time()) - 60))

    assert error.value.status_code == 401


def test_wrong_audience_is_unauthorized():
    with pytest.raises(HttpError) as error:
        decode(make_token(aud="other-app"))

    assert error.value.status_code == 401


def test_wrong_issuer_is_unauthorized():
    with pytest.raises(HttpError) as error:
        decode(make_token(iss="https://other.example.edu"))

    assert error.value.status_code == 401
