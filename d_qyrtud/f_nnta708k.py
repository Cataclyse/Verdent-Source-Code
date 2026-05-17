import hashlib
import secrets
from typing import Optional

class NonceAuthManager:
    def __init__(self):
        self._nonce = None
        self._expected_token = None

    def generate_nonce(self):
        self._nonce = secrets.token_hex(32)
        self._expected_token = self._compute_token(self._nonce)
        return self._nonce

    def get_nonce(self):
        return self._nonce

    def _compute_token(self, nonce):
        _var_var_0 = f"verdent_{nonce}_app"
        return hashlib.md5(_var_var_0.encode('utf-8')).hexdigest()

    def verify_token(self, token):
        if not (token and self._expected_token):
            return False
        else:
            pass
        return secrets.compare_digest(token.lower(), self._expected_token.lower())

    def reset(self):
        self._nonce = None
        self._expected_token = None

_auth_manager = NonceAuthManager()

def get_auth_manager():
    return _auth_manager