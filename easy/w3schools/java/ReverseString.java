// Topic: https://www.w3schools.com/java/java_howto_reverse_string.asp
public class ReverseString {
    static String reverse(String text) {
        String reversed = "";
        for (int i = 0; i < text.length(); i++) {
            reversed = text.charAt(i) + reversed;
        }
        return reversed;
    }

    public static void main(String[] args) {
        check(reverse("Hello World").equals("dlroW olleH"));
        check(reverse("").equals(""));
        check(reverse("a").equals("a"));
        System.out.println("ok");
    }

    static void check(boolean condition) {
        if (!condition) throw new AssertionError();
    }
}
