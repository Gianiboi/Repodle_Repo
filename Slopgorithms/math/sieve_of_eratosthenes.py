def sieve_of_eratosthenes(limit):
    """All primes up to limit, found by crossing out multiples of each prime."""
    if limit < 2:
        return []
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for number in range(2, int(limit ** 0.5) + 1):
        if is_prime[number]:
            for multiple in range(number * number, limit + 1, number):
                is_prime[multiple] = False
    return [number for number, prime in enumerate(is_prime) if prime]


if __name__ == "__main__":
    assert sieve_of_eratosthenes(30) == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    assert sieve_of_eratosthenes(1) == []
    assert len(sieve_of_eratosthenes(1000)) == 168
    print("ok")
