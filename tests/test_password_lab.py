import hashlib

import pytest

from password_lab.bench import argon2_rate, bcrypt_rate, fast_hash_rate, run_benchmark
from password_lab.cli import build_targets
from password_lab.crack import dictionary_attack, hash_password, verify
from password_lab.keyspace import average_crack_time, bits_of_entropy, human_time, keyspace


def test_keyspace_sizes():
    assert keyspace(8, "lower") == 26 ** 8
    assert keyspace(4, "mixed") == 62 ** 4
    assert keyspace(3, "10") == 1000


def test_entropy_and_time_helpers():
    assert round(bits_of_entropy(8, "lower"), 1) == 37.6
    assert human_time(0.5).endswith("seconds")
    assert "minutes" in human_time(120)
    assert average_crack_time(10, 100) == 5.0


def test_fast_hash_matches_hashlib():
    assert hash_password("secret", "sha256") == hashlib.sha256(b"secret").hexdigest()
    assert verify("secret", hash_password("secret", "md5"), "md5")
    assert not verify("wrong", hash_password("secret", "md5"), "md5")


def test_bcrypt_and_argon2_round_trip():
    bcrypt_hash = hash_password("secret", "bcrypt:10")
    assert verify("secret", bcrypt_hash, "bcrypt:10")
    assert not verify("wrong", bcrypt_hash, "bcrypt:10")
    argon_hash = hash_password("secret", "argon2id")
    assert verify("secret", argon_hash, "argon2id")
    assert not verify("wrong", argon_hash, "argon2id")


def test_slow_algorithms_are_slower_than_fast_ones():
    fast = fast_hash_rate("sha256", seconds=0.3)
    slow = bcrypt_rate(rounds=10, samples=2)
    assert fast > slow * 1000


def test_argon2_memory_cost_changes_rate():
    small = argon2_rate(time_cost=2, memory_mib=19, samples=2)
    large = argon2_rate(time_cost=2, memory_mib=128, samples=2)
    assert small > large


def test_benchmark_returns_every_algorithm():
    rows = run_benchmark(seconds=0.2)
    names = [row["name"] for row in rows]
    assert "MD5" in names
    assert "bcrypt cost 12" in names
    assert any(name.startswith("argon2id") for name in names)
    assert all(row["rate"] > 0 for row in rows)


def test_build_targets_limits_slow_algorithms():
    passwords = ["a", "b", "c", "d", "e"]
    targets = build_targets(passwords, ["md5", "bcrypt:12", "argon2id"])
    assert len([t for t in targets if t["algorithm"] == "md5"]) == 5
    assert len([t for t in targets if t["algorithm"] == "bcrypt:12"]) == 3


def test_dictionary_attack_recovers_fast_hashes():
    targets = [
        {"id": "md5-0", "algorithm": "md5", "hash": hash_password("letmein", "md5")},
        {"id": "sha256-0", "algorithm": "sha256", "hash": hash_password("letmein", "sha256")},
    ]
    result = dictionary_attack(targets, ["password", "letmein"], limit_seconds=5)
    assert len(result["cracked"]) == 2
    assert result["uncracked"] == []
    assert result["attempts"] >= 2


def test_dictionary_attack_reports_uncracked():
    targets = [{"id": "md5-0", "algorithm": "md5", "hash": hash_password("not-in-list", "md5")}]
    result = dictionary_attack(targets, ["password", "letmein"], limit_seconds=5)
    assert result["cracked"] == []
    assert result["uncracked"] == ["md5-0"]
