import hashlib
import time

import bcrypt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

ARGON2 = PasswordHasher()


def hash_password(password, algorithm):
    payload = password.encode()
    if algorithm in ("md5", "sha1", "sha256"):
        return hashlib.new(algorithm, payload).hexdigest()
    if algorithm.startswith("bcrypt"):
        rounds = int(algorithm.split(":")[1]) if ":" in algorithm else 12
        return bcrypt.hashpw(payload, bcrypt.gensalt(rounds=rounds)).decode()
    if algorithm == "argon2id":
        return ARGON2.hash(payload)
    raise ValueError("unknown algorithm: {}".format(algorithm))


def verify(password, stored, algorithm):
    payload = password.encode()
    if algorithm in ("md5", "sha1", "sha256"):
        return hashlib.new(algorithm, payload).hexdigest() == stored
    if algorithm.startswith("bcrypt"):
        return bcrypt.checkpw(payload, stored.encode())
    if algorithm == "argon2id":
        try:
            return ARGON2.verify(stored, payload)
        except VerifyMismatchError:
            return False
    raise ValueError("unknown algorithm: {}".format(algorithm))


def dictionary_attack(targets, wordlist, limit_seconds=30.0):
    started = time.perf_counter()
    cracked = {}
    attempts = 0
    for word in wordlist:
        if time.perf_counter() - started > limit_seconds:
            break
        for target in targets:
            if target["id"] in cracked:
                continue
            attempts += 1
            if verify(word, target["hash"], target["algorithm"]):
                cracked[target["id"]] = {
                    "id": target["id"],
                    "algorithm": target["algorithm"],
                    "password": word,
                    "attempts": attempts,
                    "seconds": round(time.perf_counter() - started, 4),
                }
        if len(cracked) == len(targets):
            break
    elapsed = time.perf_counter() - started
    return {
        "cracked": list(cracked.values()),
        "uncracked": [target["id"] for target in targets if target["id"] not in cracked],
        "attempts": attempts,
        "seconds": round(elapsed, 3),
        "rate": round(attempts / elapsed, 1) if elapsed else 0,
        "limit_seconds": limit_seconds,
    }
