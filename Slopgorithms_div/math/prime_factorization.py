def prime_factorization(n):
    """Break n into the primes that multiply to it, smallest first."""
    factors = []
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors.append(divisor)
            n //= divisor
        divisor += 1
    if n > 1:
        factors.append(n)
    return factors


if __name__ == "__main__":
    assert prime_factorization(360) == [2, 2, 2, 3, 3, 5]
    assert prime_factorization(97) == [97]
    assert prime_factorization(1) == []
    print("ok")
