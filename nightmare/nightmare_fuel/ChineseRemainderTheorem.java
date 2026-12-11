import java.math.BigInteger;
import java.util.Arrays;

public class ChineseRemainderTheorem {

    public static final class Result {
        public final BigInteger remainder;
        public final BigInteger modulus;

        Result(BigInteger remainder, BigInteger modulus) {
            this.remainder = remainder;
            this.modulus = modulus;
        }

        @Override
        public String toString() {
            return "x = " + remainder + " (mod " + modulus + ")";
        }
    }

    static BigInteger[] extendedGcd(BigInteger a, BigInteger b) {
        BigInteger oldR = a, r = b;
        BigInteger oldS = BigInteger.ONE, s = BigInteger.ZERO;
        BigInteger oldT = BigInteger.ZERO, t = BigInteger.ONE;
        while (r.signum() != 0) {
            BigInteger q = oldR.divide(r);
            BigInteger tmp = r;
            r = oldR.subtract(q.multiply(r));
            oldR = tmp;
            tmp = s;
            s = oldS.subtract(q.multiply(s));
            oldS = tmp;
            tmp = t;
            t = oldT.subtract(q.multiply(t));
            oldT = tmp;
        }
        return new BigInteger[] { oldR, oldS, oldT };
    }

    public static Result solve(long[] remainders, long[] moduli) {
        if (remainders.length != moduli.length || moduli.length == 0) {
            throw new IllegalArgumentException("need the same, non-zero number of remainders and moduli");
        }
        BigInteger x = BigInteger.ZERO;
        BigInteger m = BigInteger.ONE;
        for (int i = 0; i < moduli.length; i++) {
            if (moduli[i] <= 0) {
                throw new IllegalArgumentException("moduli must be positive");
            }
            BigInteger mi = BigInteger.valueOf(moduli[i]);
            BigInteger ai = BigInteger.valueOf(remainders[i]).mod(mi);

            BigInteger[] egcd = extendedGcd(m, mi);
            BigInteger g = egcd[0];
            BigInteger diff = ai.subtract(x);
            if (diff.mod(g).signum() != 0) {
                return null;
            }
            BigInteger step = mi.divide(g);
            BigInteger k = diff.divide(g).multiply(egcd[1]).mod(step);
            x = x.add(m.multiply(k));
            m = m.multiply(step);
            x = x.mod(m);
        }
        return new Result(x, m);
    }

    private static void check(boolean condition, String message) {
        if (!condition) {
            throw new AssertionError(message);
        }
    }

    private static boolean satisfies(Result result, long[] remainders, long[] moduli) {
        for (int i = 0; i < moduli.length; i++) {
            BigInteger mi = BigInteger.valueOf(moduli[i]);
            if (!result.remainder.mod(mi).equals(BigInteger.valueOf(remainders[i]).mod(mi))) {
                return false;
            }
        }
        return true;
    }

    public static void main(String[] args) {
        long[] remainders = { 2, 3, 2 };
        long[] moduli = { 3, 5, 7 };
        Result classic = solve(remainders, moduli);
        System.out.println("Remainders " + Arrays.toString(remainders) + " for moduli " + Arrays.toString(moduli) + ": " + classic);
        check(classic.remainder.longValue() == 23 && classic.modulus.longValue() == 105, "Sunzi's puzzle should give 23 mod 105");

        Result shared = solve(new long[] { 2, 8 }, new long[] { 6, 9 });
        check(shared.remainder.longValue() == 8 && shared.modulus.longValue() == 18, "non-coprime moduli should give 8 mod 18");

        check(solve(new long[] { 1, 2 }, new long[] { 4, 6 }) == null, "contradicting congruences must have no solution");

        long[] bigRemainders = { 123456789L, 987654321L, -5L };
        long[] bigModuli = { 1000000007L, 998244353L, 1000000009L };
        Result big = solve(bigRemainders, bigModuli);
        check(satisfies(big, bigRemainders, bigModuli), "large moduli must be satisfied");

        java.util.Random random = new java.util.Random(42);
        for (int trial = 0; trial < 1000; trial++) {
            int n = 1 + random.nextInt(4);
            long[] ms = new long[n];
            long[] rs = new long[n];
            long secret = random.nextInt(1000000);
            for (int i = 0; i < n; i++) {
                ms[i] = 1 + random.nextInt(60);
                rs[i] = secret % ms[i];
            }
            Result r = solve(rs, ms);
            check(r != null && satisfies(r, rs, ms), "a system built from a real number must be solvable");
        }
        System.out.println("ok");
    }
}
