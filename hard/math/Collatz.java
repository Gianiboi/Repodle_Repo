import java.util.HashMap;
import java.util.Map;

public class Collatz {

    static Map<Long, Integer> cache = new HashMap<>();

    public static int calculateCollatz(long n, boolean collatzOp){

        if(n < 1 || n > Long.MAX_VALUE){
            throw new IllegalArgumentException("Start value must be greater than 0");
        }

        if(collatzOp){
            int steps = 0;
            while (n != 1) {
                if (cache.containsKey(n)) {
                    steps += cache.get(n);
                    break;
                }

                if ((n & 1) == 0) {
                    n /= 2;
                } else {
                    n = 3 * n + 1;
                }
                steps++;
            }
            cache.put(n, steps);
            return steps;
        }else{
            int steps = 0;

            while (n != 1) {
                if ((n & 1) == 0) {
                    n /= 2;
                } else {
                    n = 3 * n + 1;
                }
                steps++;
            }
            return steps;
        }
    }
}
