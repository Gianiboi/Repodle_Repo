import java.util.HashSet;
import java.util.Set;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * The InputParser class is responsible for filtering text to include only allowed characters.
 * It provides a method to filter a given string based on a predefined set of allowed characters.
 *
 * @author Midas Pavia Dominguez
 */
public final class InputParser {

    private static final Logger logger = Logging.getLogger(InputParser.class.getName());

    /**
     * Private constructor to prevent instantiation.
     */
    private InputParser() {
    }

    /**
     * Filters the input text to include only allowed characters.
     * The allowed characters are: a-z, A-Z, äöüÄÖÜ, 0-9, and the following symbols: .,:;-!? '()"%@+*[]{}/\&#$.
     *
     * @param text the input text to be filtered
     * @return the filtered text containing only allowed characters
     */
    @SuppressWarnings("MethodWithMultipleReturnPoints") // This method is easier to read with multiple return points
    public static String filterText(String text) {
        logger.log(Level.INFO, "Filtering text");
        if (text == null) {
            logger.log(Level.WARNING, "The input text is null, replacing with an empty string.");
            return ""; // Return an empty string if input is null
        }
        StringBuilder filteredText = new StringBuilder();
        //noinspection BooleanVariableAlwaysNegated
        boolean firstIllegalCharLogged = false;

        String allowedChars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZäöüÄÖÜ0123456789.,:;-!? '()\"%@+*[]{}/\\\\&#$";
        Set<Character> allowedSet = new HashSet<>();
        for (char c : allowedChars.toCharArray()) {
            allowedSet.add(c);
        }

        for (char c : text.toCharArray()) {
            if (allowedSet.contains(c)) {
                filteredText.append(c);
            } else {
                if (!firstIllegalCharLogged) {
                    logger.log(Level.WARNING, "First illegal character found: {0}", c);
                    firstIllegalCharLogged = true;
                }
                logger.log(Level.FINEST, "Character {0} is not allowed and will be removed.", c);
            }
        }

        String returnString = filteredText.toString();
        logger.log(Level.FINEST, "Filtered text: {0}", returnString);
        return returnString;
    }
}