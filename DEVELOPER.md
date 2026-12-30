# Developer guide

How the lab is built, file by file, and how to add an algorithm or a policy question.

## Flow

The lab does two things: it measures how fast each password storage algorithm runs on this machine, and it attacks hashes it generated itself with a dictionary. The gap between the two numbers is the lesson: a fast algorithm means an attacker tries millions of guesses per second, a slow one means every guess costs time and memory.

## Files

### `password_lab/bench.py`

- `fast_hash_rate` measures MD5, SHA-1 and SHA-256 with `hashlib` over a fixed number of seconds.
- `bcrypt_rate` hashes a few passwords with bcrypt and measures the wall clock, because bcrypt is deliberately slow and cannot be measured any other way.
- `argon2_rate` does the same with `argon2-cffi`, taking the memory cost, the time cost and the parallelism.
- `run_benchmark` walks every algorithm and returns the table of rates and per hash times.

### `password_lab/crack.py`

`hash_password` and `verify` handle each algorithm with its own verification path (bcrypt and Argon2id verify through their libraries, not by comparing strings). `dictionary_attack` walks the wordlist, tries it against every target that has not fallen yet, and records the attempts and the wall clock for each password it recovers. `limit_seconds` stops a run instead of letting it hang.

### `password_lab/keyspace.py`

The policy maths: search space size, entropy in bits, average time to exhaust a space at a given guess rate, and a human readable duration.

### `password_lab/cli.py`

Four commands: `bench` measures and writes JSON, `crack` builds targets from `data/passwords.txt` and attacks them with `data/wordlist.txt`, `report` builds the Markdown report from both results, and `keyspace` answers a policy question directly.

One detail worth knowing: `build_targets` only generates the slow algorithms for the first three passwords, because each of those hashes costs a fraction of a second and the full list would take hours. The report states that plainly.

### `data/`

`passwords.txt` is a training list of well known weak passwords. `wordlist.txt` is that list plus decoys (common words with years and symbols) so the attack looks like a real dictionary.

### `reports/`

`bench.json` and `crack.json` are the real results from a run on this machine, and `password-lab.md` is the final report with the comparison and the recommendation.

### `tests/`

The tests check that hashes verify and reject correctly, that the slow algorithms really are thousands of times slower than the fast ones, that a larger Argon2id memory cost lowers the rate, and that the attack recovers what is in the dictionary and leaves out what is not.

## Adding an algorithm

1. Handle it in `hash_password` and `verify` in `crack.py`.
2. Measure it in `run_benchmark` in `bench.py`.
3. Add a test in `tests/test_password_lab.py` covering the correct and the wrong input.
4. Run `python3 -m password_lab report` so the table is regenerated.
