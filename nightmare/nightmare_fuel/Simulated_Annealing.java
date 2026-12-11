import java.util.Random;

/**
 * Simulated annealing applied to the Travelling Salesman Problem.
 *
 * A random set of cities is generated, then the tour is improved by repeatedly
 * reversing a random segment (2-opt move). Worse tours are accepted with
 * probability exp(-delta / T), where the temperature T cools geometrically.
 */
public class Simulated_Annealing {

    static final int NUM_CITIES = 40;
    static final double START_TEMP = 1000.0;
    static final double END_TEMP = 1e-3;
    static final double COOLING_RATE = 0.9995;
    static final int ITERATIONS_PER_TEMP = 100;

    static final Random rng = new Random(42);

    static double[][] cities = new double[NUM_CITIES][2];

    private static double distance(int a, int b) {
        double dx = cities[a][0] - cities[b][0];
        double dy = cities[a][1] - cities[b][1];
        return Math.sqrt(dx * dx + dy * dy);
    }

    public static double tourLength(int[] tour) {
        double length = 0.0;
        for (int i = 0; i < tour.length; i++) {
            length += distance(tour[i], tour[(i + 1) % tour.length]);
        }
        return length;
    }

    /** Change in tour length if the segment tour[i..j] is reversed (i < j). */
    private static double twoOptDelta(int[] tour, int i, int j) {
        int n = tour.length;
        int a = tour[(i - 1 + n) % n];
        int b = tour[i];
        int c = tour[j];
        int d = tour[(j + 1) % n];
        return distance(a, c) + distance(b, d) - distance(a, b) - distance(c, d);
    }

    private static void reverse(int[] tour, int i, int j) {
        while (i < j) {
            int tmp = tour[i];
            tour[i] = tour[j];
            tour[j] = tmp;
            i++;
            j--;
        }
    }

    public static int[] anneal(int[] initial) {
        int n = initial.length;
        int[] current = initial.clone();
        double currentLength = tourLength(current);

        int[] best = current.clone();
        double bestLength = currentLength;

        double temp = START_TEMP;
        long step = 0;

        while (temp > END_TEMP) {
            for (int k = 0; k < ITERATIONS_PER_TEMP; k++) {
                int i = 1 + rng.nextInt(n - 1);
                int j = 1 + rng.nextInt(n - 1);
                if (i == j) continue;
                if (i > j) { int t = i; i = j; j = t; }

                double delta = twoOptDelta(current, i, j);

                if (delta < 0 || rng.nextDouble() < Math.exp(-delta / temp)) {
                    reverse(current, i, j);
                    currentLength += delta;

                    if (currentLength < bestLength) {
                        bestLength = currentLength;
                        best = current.clone();
                    }
                }
            }

            if (step % 2000 == 0) {
                System.out.printf("T = %10.4f   current = %9.2f   best = %9.2f%n",
                        temp, currentLength, bestLength);
            }
            temp *= COOLING_RATE;
            step++;
        }
        return best;
    }

    public static void main(String[] args) {
        for (int i = 0; i < NUM_CITIES; i++) {
            cities[i][0] = rng.nextDouble() * 1000;
            cities[i][1] = rng.nextDouble() * 1000;
        }

        int[] tour = new int[NUM_CITIES];
        for (int i = 0; i < NUM_CITIES; i++) tour[i] = i;

        System.out.printf("Initial tour length: %.2f%n%n", tourLength(tour));

        int[] best = anneal(tour);

        System.out.printf("%nBest tour length: %.2f%n", tourLength(best));
        System.out.print("Tour: ");
        for (int city : best) System.out.print(city + " ");
        System.out.println(best[0]);
    }
}
