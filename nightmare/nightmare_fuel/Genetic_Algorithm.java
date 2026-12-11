import java.util.Arrays;
import java.util.Random;

/**
 * Genetic algorithm applied to the 0/1 Knapsack Problem.
 *
 * Each individual is a bit string: bit i says whether item i is packed.
 * Overweight solutions are penalised. Evolution uses tournament selection,
 * single-point crossover, bit-flip mutation and elitism.
 */
public class Genetic_Algorithm {

    static final int NUM_ITEMS = 50;
    static final int POPULATION_SIZE = 200;
    static final int GENERATIONS = 500;
    static final double CROSSOVER_RATE = 0.9;
    static final double MUTATION_RATE = 1.0 / NUM_ITEMS;
    static final int TOURNAMENT_SIZE = 4;
    static final int ELITE_COUNT = 2;

    static final Random rng = new Random(42);

    static int[] weights = new int[NUM_ITEMS];
    static int[] values = new int[NUM_ITEMS];
    static int capacity;

    public static int totalWeight(boolean[] genes) {
        int w = 0;
        for (int i = 0; i < genes.length; i++) if (genes[i]) w += weights[i];
        return w;
    }

    public static int totalValue(boolean[] genes) {
        int v = 0;
        for (int i = 0; i < genes.length; i++) if (genes[i]) v += values[i];
        return v;
    }

    /** Value of the packed items, heavily penalised for exceeding capacity. */
    public static double fitness(boolean[] genes) {
        int w = totalWeight(genes);
        int v = totalValue(genes);
        if (w <= capacity) return v;
        return v - 10.0 * (w - capacity);
    }

    private static boolean[] randomIndividual() {
        boolean[] genes = new boolean[NUM_ITEMS];
        for (int i = 0; i < NUM_ITEMS; i++) genes[i] = rng.nextDouble() < 0.3;
        return genes;
    }

    private static boolean[] tournamentSelect(boolean[][] pop, double[] fit) {
        int best = rng.nextInt(pop.length);
        for (int k = 1; k < TOURNAMENT_SIZE; k++) {
            int challenger = rng.nextInt(pop.length);
            if (fit[challenger] > fit[best]) best = challenger;
        }
        return pop[best];
    }

    private static boolean[][] crossover(boolean[] a, boolean[] b) {
        boolean[] c1 = a.clone();
        boolean[] c2 = b.clone();
        if (rng.nextDouble() < CROSSOVER_RATE) {
            int point = 1 + rng.nextInt(NUM_ITEMS - 1);
            for (int i = point; i < NUM_ITEMS; i++) {
                c1[i] = b[i];
                c2[i] = a[i];
            }
        }
        return new boolean[][] { c1, c2 };
    }

    private static void mutate(boolean[] genes) {
        for (int i = 0; i < genes.length; i++) {
            if (rng.nextDouble() < MUTATION_RATE) genes[i] = !genes[i];
        }
    }

    private static Integer[] sortedIndicesByFitness(double[] fit) {
        Integer[] idx = new Integer[fit.length];
        for (int i = 0; i < idx.length; i++) idx[i] = i;
        Arrays.sort(idx, (x, y) -> Double.compare(fit[y], fit[x]));
        return idx;
    }

    public static boolean[] evolve() {
        boolean[][] population = new boolean[POPULATION_SIZE][];
        for (int i = 0; i < POPULATION_SIZE; i++) population[i] = randomIndividual();

        boolean[] best = population[0];
        double bestFitness = Double.NEGATIVE_INFINITY;

        for (int gen = 0; gen < GENERATIONS; gen++) {
            double[] fit = new double[POPULATION_SIZE];
            double sum = 0;
            for (int i = 0; i < POPULATION_SIZE; i++) {
                fit[i] = fitness(population[i]);
                sum += fit[i];
                if (fit[i] > bestFitness) {
                    bestFitness = fit[i];
                    best = population[i].clone();
                }
            }

            if (gen % 50 == 0 || gen == GENERATIONS - 1) {
                System.out.printf("Gen %4d   best = %8.1f   avg = %8.1f%n",
                        gen, bestFitness, sum / POPULATION_SIZE);
            }

            boolean[][] next = new boolean[POPULATION_SIZE][];
            Integer[] ranked = sortedIndicesByFitness(fit);
            for (int e = 0; e < ELITE_COUNT; e++) next[e] = population[ranked[e]].clone();

            int n = ELITE_COUNT;
            while (n < POPULATION_SIZE) {
                boolean[] p1 = tournamentSelect(population, fit);
                boolean[] p2 = tournamentSelect(population, fit);
                boolean[][] children = crossover(p1, p2);
                for (boolean[] child : children) {
                    if (n >= POPULATION_SIZE) break;
                    mutate(child);
                    next[n++] = child;
                }
            }
            population = next;
        }
        return best;
    }

    public static void main(String[] args) {
        int weightSum = 0;
        for (int i = 0; i < NUM_ITEMS; i++) {
            weights[i] = 1 + rng.nextInt(50);
            values[i] = 1 + rng.nextInt(100);
            weightSum += weights[i];
        }
        capacity = weightSum / 3;

        System.out.println("Items: " + NUM_ITEMS + "   capacity: " + capacity + "\n");

        boolean[] best = evolve();

        System.out.printf("%nBest value: %d   weight: %d / %d%n",
                totalValue(best), totalWeight(best), capacity);
        System.out.print("Packed items: ");
        for (int i = 0; i < NUM_ITEMS; i++) if (best[i]) System.out.print(i + " ");
        System.out.println();
    }
}
