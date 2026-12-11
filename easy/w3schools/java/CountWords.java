// Topic: https://www.w3schools.com/java/java_howto_count_words.asp
public class CountWords {
    static int countWords(String text) {
        String trimmed = text.trim();
        if (trimmed.isEmpty()) {
            return 0;
        }
        return trimmed.split("\\s+").length;
    }

    public static void main(String[] args) {
        check(countWords("One Two Three Four") == 4);
        check(countWords("  spaced   out  ") == 2);
        check(countWords("") == 0);
        System.out.println("ok");
    }

    static void check(boolean condition) {
        if (!condition) throw new AssertionError();
    }
}
