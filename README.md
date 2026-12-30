# password-lab

A measured password storage lab: hash the same passwords with MD5, SHA-1, SHA-256, bcrypt and Argon2id, benchmark how fast each one really runs on this host, attack the generated hashes with a dictionary, and read the difference as crack time rather than opinion.

![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)

## What it does

- Generates hashes for a list of weak passwords across five algorithms, including bcrypt cost 12 and Argon2id with real memory costs.
- Benchmarks each algorithm on the machine it runs on: hashes per second, seconds per hash, and the average time to walk the full eight character lowercase keyspace.
- Runs a real dictionary attack against those hashes and records the attempts, the wall clock and which hashes fell.
- Writes a Markdown report that compares the algorithms and turns the numbers into storage guidance.

## Measured results

From `reports/bench.json` on the host that produced this repository (single core, Python standard library and `argon2-cffi`):

| Algorithm | Hashes per second | Seconds per hash | Time to try 26^8 candidates |
| --- | --- | --- | --- |
| MD5 | 1,589,962 | 0.000001 | 18.2 hours |
| SHA1 | 1,726,341 | 0.000001 | 16.8 hours |
| SHA256 | 1,757,840 | 0.000001 | 16.5 hours |
| bcrypt cost 10 | 20 | 0.050544 | 167.3 years |
| bcrypt cost 12 | 5 | 0.199111 | 659.2 years |
| argon2id m=19MiB t=2 | 56 | 0.017884 | 59.2 years |
| argon2id m=64MiB t=3 | 9 | 0.106145 | 351.4 years |
| argon2id m=256MiB t=3 | 2 | 0.467840 | 1.55e+03 years |

Dictionary attack over the generated targets: **96 of 96 recovered in 1.83 seconds** at 769 guesses per second, because the dictionary contained the passwords. The point is the shape of the curve, not the count: every fast hash falls in the first pass, and each bcrypt or Argon2id verification costs two to five hundred times the price of an MD5 verification, which is what the attacker pays per guess.

## Why this matters for storage

- **MD5, SHA-1, SHA-256 and NTLM** are designed for speed. NTLM is MD4, so it cracks at MD5 speed. At the rates above, and thousands of times faster on a GPU, an eight character lowercase password is not a secret.
- **bcrypt** forces a fixed work factor per hash. Cost 12 costs about 200 ms per guess here, which is fine for a login and fatal for a cracking rig's throughput.
- **Argon2id** adds a memory cost on top of the time cost. Memory is the resource that is expensive to parallelise on GPUs and ASICs, which is why RFC 9106 recommends it.

## Installation

```bash
git clone https://github.com/MohamedAbuAl-Saud/password-lab.git
cd password-lab
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```bash
python3 -m password_lab bench --seconds 1.2 --json-out reports/bench.json
python3 -m password_lab crack --limit 25 --json-out reports/crack.json
python3 -m password_lab report --md-out reports/password-lab.md
python3 -m password_lab keyspace --length 8 --charset lower --rate 10000000000
```

```
MD5                           1,589,962 hashes/s     0.000001 s/hash
SHA256                        1,757,840 hashes/s     0.000001 s/hash
bcrypt cost 12                        5 hashes/s     0.199111 s/hash
argon2id m=64MiB t=3                  9 hashes/s     0.106145 s/hash
argon2id m=256MiB t=3                 2 hashes/s     0.467840 s/hash
```

`keyspace` answers the policy question directly:

```
keyspace 208,827,064,576 (37.6 bits)
average time at 10,000,000,000 guesses/s: 10.4 seconds
```

## Hashcat in the same lab

`hashcat` was not installed in the environment that built this repository, so the numbers above are measured in Python on one CPU core. The equivalent hashcat commands for a GPU rig are:

```bash
hashcat -m 0    hashes-md5.txt    data/wordlist.txt      # MD5
hashcat -m 100  hashes-sha1.txt   data/wordlist.txt      # SHA1
hashcat -m 1400 hashes-sha256.txt data/wordlist.txt      # SHA256
hashcat -m 1000 hashes-ntlm.txt   data/wordlist.txt      # NTLM
hashcat -m 3200 hashes-bcrypt.txt data/wordlist.txt      # bcrypt
hashcat -m 34100 hashes-argon2.txt data/wordlist.txt     # Argon2id
```

`password_lab.crack.hash_password` produces the same digests, so the files can be generated here and fed to hashcat on a machine where it is installed.

## Screenshots

Benchmark on the build host:

![Benchmark](docs/screenshots/benchmark.png)

Dictionary attack over the generated targets:

![Crack](docs/screenshots/crack.png)

Test suite:

![Tests](docs/screenshots/tests.png)

## Project layout

```
password_lab/
  bench.py       rate measurement for fast hashes, bcrypt and Argon2id
  crack.py       hashing, verification and the dictionary attack
  keyspace.py    search space, entropy and human readable crack times
  cli.py         bench, crack, report and keyspace commands
data/
  passwords.txt  the lab password list
  wordlist.txt   the dictionary used by the attack
reports/         generated JSON results and the Markdown report
tests/           unit tests for hashing, benchmarks and the attack
```

## Tests

```bash
python3 -m pytest tests -v
```

## Legal warning

This lab exists to show why password storage choices matter. Every hash in this repository was generated here from a lab password list, and the attack runs against those hashes only. Cracking hashes that belong to someone else, or that you obtained without written permission, is illegal in most countries and is not what this tool is for. Use it on your own data, in your own lab, with passwords you own.

## License

MIT, see [LICENSE](LICENSE).

## Author

Mohamed Abu Al-Saud Izzat
Telegram: @A_Y_TR

## Copyright

© 2026 Mohamed Abu Al-Saud Izzat. All rights reserved.
