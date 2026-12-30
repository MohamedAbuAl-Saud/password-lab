import hashlib
import time

import bcrypt
from argon2.low_level import Type, hash_secret_raw

ALGORITHMS = ["md5", "sha1", "sha256"]


def fast_hash_rate(algorithm, seconds=1.5):
    payload = b"benchmark-password"
    started = time.perf_counter()
    count = 0
    while True:
        hashlib.new(algorithm, payload + str(count).encode()).digest()
        count += 1
        if count % 2048 == 0 and time.perf_counter() - started >= seconds:
            break
    elapsed = time.perf_counter() - started
    return count / elapsed


def bcrypt_rate(rounds, samples=4):
    payload = b"benchmark-password"
    started = time.perf_counter()
    for index in range(samples):
        bcrypt.hashpw(payload + str(index).encode(), bcrypt.gensalt(rounds=rounds))
    elapsed = time.perf_counter() - started
    return samples / elapsed


def argon2_rate(time_cost=3, memory_mib=64, parallelism=1, samples=3):
    started = time.perf_counter()
    for index in range(samples):
        hash_secret_raw(
            secret=b"benchmark-password" + str(index).encode(),
            salt=b"0123456789abcdef",
            time_cost=time_cost,
            memory_cost=memory_mib * 1024,
            parallelism=parallelism,
            hash_len=32,
            type=Type.ID,
        )
    elapsed = time.perf_counter() - started
    return samples / elapsed


def run_benchmark(seconds=1.5):
    results = []
    for algorithm in ALGORITHMS:
        rate = fast_hash_rate(algorithm, seconds=seconds)
        results.append({"name": algorithm.upper(), "rate": rate, "seconds_per_hash": 1 / rate, "kind": "fast"})
    for rounds in (10, 12):
        rate = bcrypt_rate(rounds)
        results.append({"name": "bcrypt cost {}".format(rounds), "rate": rate, "seconds_per_hash": 1 / rate, "kind": "slow"})
    for memory_mib, time_cost in ((19, 2), (64, 3), (256, 3)):
        rate = argon2_rate(time_cost=time_cost, memory_mib=memory_mib)
        results.append({
            "name": "argon2id m={}MiB t={}".format(memory_mib, time_cost),
            "rate": rate,
            "seconds_per_hash": 1 / rate,
            "kind": "slow",
        })
    return results
