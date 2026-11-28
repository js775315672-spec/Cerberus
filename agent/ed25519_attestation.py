"""Optional pinned public-key verification; no signing key in verifier."""
import json, hashlib, base64, time

def verify(attestation, public_key, pinned_key_sha256, head, artifact, run_id, now=None):
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        if hashlib.sha256(public_key).hexdigest() != pinned_key_sha256:
            return False
        body = attestation['body']
        if set(body) != {'head_sha','artifact_sha256','run_id','issued_at','expires_at','status'}:
            return False
        if (body['head_sha'],body['artifact_sha256'],body['run_id'],body['status']) != (head,artifact,run_id,'PASS'):
            return False
        if not all(isinstance(v,str) and v for v in (head,artifact,run_id)) or len(artifact)!=64 or any(c not in '0123456789abcdef' for c in artifact):
            return False
        now = time.time() if now is None else now
        a,b = body['issued_at'],body['expires_at']
        if type(a) is not int or type(b) is not int or not a <= now < b or b-a > 3600:
            return False
        Ed25519PublicKey.from_public_bytes(public_key).verify(base64.b64decode(attestation['signature'],validate=True),json.dumps(body,sort_keys=True,separators=(',',':')).encode())
        return True
    except Exception:
        return False
