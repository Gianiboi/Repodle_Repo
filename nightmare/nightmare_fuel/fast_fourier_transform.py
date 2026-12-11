import cmath


def discrete_fourier_transform(signal):
    """Direct O(n^2) version: compare the signal with every frequency in turn."""
    n = len(signal)
    return [
        sum(signal[t] * cmath.exp(-2j * cmath.pi * k * t / n) for t in range(n))
        for k in range(n)
    ]


def fast_fourier_transform(signal):
    """Cooley-Tukey radix-2: split into even and odd samples, transform each half,
    then combine them with twiddle factors. O(n log n); n must be a power of two."""
    n = len(signal)
    if n == 1:
        return [complex(signal[0])]
    if n & (n - 1):
        raise ValueError("length must be a power of two")
    even = fast_fourier_transform(signal[0::2])
    odd = fast_fourier_transform(signal[1::2])
    result = [0j] * n
    for k in range(n // 2):
        twiddle = cmath.exp(-2j * cmath.pi * k / n) * odd[k]
        result[k] = even[k] + twiddle
        result[k + n // 2] = even[k] - twiddle
    return result


def inverse_fast_fourier_transform(spectrum):
    """Run the forward transform on the conjugates, then conjugate and scale back."""
    n = len(spectrum)
    forward = fast_fourier_transform([value.conjugate() for value in spectrum])
    return [value.conjugate() / n for value in forward]


def strongest_frequencies(signal, sample_rate, count=2):
    """Frequencies in hertz with the largest amplitude in a real-valued signal."""
    n = len(signal)
    spectrum = fast_fourier_transform(signal)
    half = [(abs(spectrum[k]), k * sample_rate / n) for k in range(1, n // 2)]
    return [frequency for _, frequency in sorted(half, reverse=True)[:count]]


if __name__ == "__main__":
    import random

    def close(a, b):
        return all(abs(x - y) < 1e-9 for x, y in zip(a, b))

    for size in (1, 2, 8, 64):
        data = [complex(random.uniform(-1, 1), random.uniform(-1, 1)) for _ in range(size)]
        assert close(fast_fourier_transform(data), discrete_fourier_transform(data))
        assert close(inverse_fast_fourier_transform(fast_fourier_transform(data)), data)

    # A 50 Hz tone plus a quieter 120 Hz tone, sampled 1024 times per second
    rate = 1024
    samples = [cmath.sin(2 * cmath.pi * 50 * t / rate).real
               + 0.5 * cmath.sin(2 * cmath.pi * 120 * t / rate).real for t in range(rate)]
    assert strongest_frequencies(samples, rate) == [50.0, 120.0]

    try:
        fast_fourier_transform([1, 2, 3])
        raise AssertionError("odd length accepted")
    except ValueError:
        pass
    print("ok")
