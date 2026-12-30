import math

CHARSETS = {
    "lower": 26,
    "lower_digit": 36,
    "mixed": 62,
    "mixed_symbol": 94,
}


def keyspace(length, charset="lower"):
    if charset in CHARSETS:
        size = CHARSETS[charset]
    else:
        size = int(charset)
    return size ** length


def human_time(seconds):
    units = [(31536000, "years"), (86400, "days"), (3600, "hours"), (60, "minutes"), (1, "seconds")]
    if seconds < 1:
        return "{:.3f} seconds".format(seconds)
    for size, name in units:
        if seconds >= size:
            value = seconds / size
            if name == "years" and value > 1000:
                return "{:.2e} years".format(value)
            return "{:.1f} {}".format(value, name)
    return "{:.3f} seconds".format(seconds)


def average_crack_time(rate, space):
    if rate <= 0:
        return float("inf")
    return (space / 2.0) / rate


def bits_of_entropy(length, charset="lower"):
    size = CHARSETS.get(charset, charset)
    if isinstance(size, str):
        size = int(size)
    return length * math.log2(size)
