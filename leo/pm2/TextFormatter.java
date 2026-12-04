import java.util.List;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Responsible for formatting text by setting linebreaks in the text blocks.
 * It includes methods to change when it sets the newline characters.
 *
 * @author Leo Widmer
 */
public class TextFormatter {

    private static final Logger logger = Logging.getLogger(TextFormatter.class.getName());
    private int lineLength;
    private boolean formattingEnabled;

    /**
     * The constructor sets the default line length to 0 and disables text formatting
     */
    public TextFormatter() {
        lineLength = 0;
        formattingEnabled = false;
    }

    /**
     * Sets the amount of characters after which a linebreak should be added.
     * If a word exceeds the limit, the next whitespace is used to break to a new line.
     *
     * @param newLineLength the amount of characters
     * @throws IllegalArgumentException if line length is lower than zero
     */
    public void setLineLength(int newLineLength) {
        if (newLineLength <= 0) {
            logger.log(Level.WARNING, "Received illegal line length: {0}", newLineLength);
            throw new IllegalArgumentException("Line length can't be zero or negative");
        }
        lineLength = newLineLength;
        formattingEnabled = true;

        logger.info("Enabled text formatting");
        logger.log(Level.INFO, "Set line length to {0}", newLineLength);
    }

    /**
     * Disables text formatting.
     * Can be enabled again by setting a new line length
     */
    public void setRaw() {
        formattingEnabled = false;
        logger.log(Level.INFO, "Disabled text formatting");
    }

    /**
     * Accepts a list of strings and formats the content
     *
     * @param textList the list of strings to be formatted
     * @return a string with the formatted text from the list
     * @throws NullPointerException     if the list is null
     * @throws IllegalArgumentException if the list is empty
     */
    public String getFormattedText(List<String> textList) {

        if (textList == null) {
            logger.log(Level.SEVERE, "Received list is null. Aborting...");
            throw new NullPointerException("The list of text is null");
        }

        if (textList.isEmpty()) {
            logger.log(Level.WARNING, "Received list is empty. Aborting...");
            throw new IllegalArgumentException("The list of text is empty");
        }

        StringBuilder sb = new StringBuilder();

        for (int i = 0; i < textList.size(); i++) {
            if (formattingEnabled) {
                logger.log(Level.INFO, "Formatting paragraph {0} with line length {1}", new Object[]{i, lineLength});
                sb.append(getFormattedParagraph(textList.get(i))).append("\n");
            } else {
                logger.log(Level.INFO, "Formatting paragraph {0} raw", i);
                sb.append(i + 1).append(": ").append(textList.get(i)).append("\n");
            }
            logger.log(Level.INFO, "Processed paragraph {0}", i);
        }

        logger.log(Level.FINEST, "Result text: \n {0}", sb);
        return sb.toString();
    }

    /**
     * Adds linebreak characters to a paragraph
     *
     * @param paragraph an unformatted string
     * @return the string with linebreaks
     */
    private String getFormattedParagraph(String paragraph) {
        logger.log(Level.FINEST, "Received paragraph {0}", paragraph);
        String paragraphWithLineBreaks;

        if (paragraph.length() <= lineLength) {
            logger.log(Level.INFO, "Skipped formatting for short paragraph(length: {0})", lineLength);
            logger.log(Level.FINEST, "Paragraph content:\n{0}", paragraph);
            paragraphWithLineBreaks = paragraph;
        } else {
            StringBuilder sb = new StringBuilder();
            int index = 0;
            int indexOfLastWhitespace = 0;

            while (index + lineLength < paragraph.length()) {
                String substring = paragraph.substring(index, index + lineLength + 1);
                indexOfLastWhitespace = substring.lastIndexOf(' ');
                logger.log(Level.INFO, "Processing substring between characters {0}-{1}", new Object[]{index, index + lineLength});
                logger.log(Level.FINEST, "Substring content:\n {0}", substring);

                if (indexOfLastWhitespace == -1) {
                    sb.append(substring, 0, lineLength).append("\n");
                    logger.log(Level.INFO, "Substring does not contain whitespace. Splitting at last character {0}", index);
                    index += lineLength;
                } else {
                    sb.append(substring, 0, indexOfLastWhitespace + 1).append("\n");
                    logger.log(Level.INFO, "Substring contains whitespace. Splitting at whitespace character {0}", indexOfLastWhitespace);
                    index += indexOfLastWhitespace + 1;
                }
            }

            logger.log(Level.INFO, "Found {0} remaining characters ", paragraph.length() - index);
            if (paragraph.length() - index > 0) {
                sb.append(paragraph, index, paragraph.length());
                logger.log(Level.INFO, "Appended remaining characters ");
            }

            paragraphWithLineBreaks = sb.toString();
        }
        logger.log(Level.INFO, "Formatting completed");
        logger.log(Level.FINEST, "Result paragraph: \n {0}", paragraphWithLineBreaks);
        return paragraphWithLineBreaks;
    }
}