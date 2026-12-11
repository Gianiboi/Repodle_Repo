import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.logging.Level;
import java.util.logging.Logger;

/**
 * Indexes words from a list of strings. A word is defined as a string with at least 2 letters.
 *
 * @author Leo Widmer
 */
public final class TextIndexer {
    private static final Logger logger = Logging.getLogger(TextIndexer.class.getName());
    private static final int MIN_AMOUNT_OF_WORDS = 3;
    private static final int MIN_WORD_LENGTH = 2;

    private TextIndexer() {
        throw new IllegalStateException("Utility class");
    }

    /**
     * Indexes all words from a list and returns a formatted string containing the words that were written more than three times.
     * The result also contains the paragraphs where the word was found. If multiple words are found the result will be multiline.
     * Format: Tigurini 2,5,10,11
     *
     * @param textList a list with strings to index
     * @return a string containing the word and the comma separated paragraph numbers
     * @throws NullPointerException     if list of text is null
     * @throws IllegalArgumentException if list of text is empty
     */
    public static String getIndex(List<String> textList) {
        if (textList == null) {
            logger.log(Level.SEVERE, "Received text list is null. Aborting...");
            throw new NullPointerException("The list of text is null.");
        }

        if (textList.isEmpty()) {
            logger.log(Level.WARNING, "Received text list is empty, Aborting...");
            throw new IllegalArgumentException("The list of text is empty");
        }

        List<String> filteredList = removeNonWordChars(textList);
        Map<String, Map<Integer, Integer>> wordIndex = new TreeMap<>();
        logger.log(Level.INFO, "Started indexing text");
        for (int currentParagraph = 0; currentParagraph < filteredList.size(); currentParagraph++) {
            String[] words = filteredList.get(currentParagraph).split("\\s");
            List<String> wordList = new ArrayList<>(Arrays.asList(words));

            logger.log(Level.INFO, "Indexing paragraph {0}", currentParagraph);
            indexParagraph(wordIndex, wordList, currentParagraph);
        }

        String indexSummary = createIndexSummary(wordIndex);

        logger.log(Level.INFO, "Finished indexing text.");
        logger.log(Level.FINEST, "Result:\n{0}", indexSummary);
        return indexSummary;
    }

    /**
     * Indexes all words and their count from a paragraph in the word index
     *
     * @param wordIndex       the word index map
     * @param wordList        a list of all words inside a paragraph
     * @param paragraphNumber the paragraph number
     */
    private static void indexParagraph(Map<String, Map<Integer, Integer>> wordIndex, List<String> wordList, int paragraphNumber) {
        Iterator<String> iterator = wordList.iterator();

        while (iterator.hasNext()) {
            String word = iterator.next();
            logger.log(Level.FINEST, "Indexing word [{0}]", word);
            if (word.length() < MIN_WORD_LENGTH) {
                logger.log(Level.INFO, "Removing Word [{0}] Reason: Word is shorter than {1} character(s), ", new Object[]{word, MIN_WORD_LENGTH});
                iterator.remove();
            }
        }

        for (String word : wordList) {
            // the first letter of a word needs to be uppercase
            word = word.toLowerCase();
            String firstLetter = word.substring(0, 1).toUpperCase();
            String rest = word.substring(1);
            word = firstLetter + rest;

            if (wordIndex.containsKey(word) && wordIndex.get(word).containsKey(paragraphNumber)) {
                Map<Integer, Integer> occurrence = wordIndex.get(word);
                occurrence.put(paragraphNumber, occurrence.get(paragraphNumber) + 1);
                wordIndex.put(word, occurrence);
                logger.log(Level.FINEST, "Added known word to index");
            }
            // add paragraph to the inner map if a known word appears in a new paragraph
            else if (wordIndex.containsKey(word) && !wordIndex.get(word).containsKey(paragraphNumber)) {
                wordIndex.get(word).put(paragraphNumber, 1);
                logger.log(Level.FINEST, "Added known word to index");
            } else {
                Map<Integer, Integer> occurrences = new HashMap<>();
                occurrences.put(paragraphNumber, 1);
                wordIndex.put(word, occurrences);
                logger.log(Level.FINEST, "Added new word to index");
            }
        }
    }

    /**
     * Helper method to remove non word characters like commas, periods or numbers
     * Strings like 'System.out.println' are counted as one word, since they are not separated by a whitespace
     *
     * @param textList list with unfiltered text
     * @return list with filtered text
     */
    private static List<String> removeNonWordChars(List<String> textList) {
        logger.log(Level.INFO, "Started paragraph filtering");
        // Matches all non word characters before and after a word
        String regexGetLeadingAndTrailingSymbol = "\\s[^\\wäöüÄÖÜ]+|[^\\wäöüÄÖÜ]+\\s";
        // Matches all non word characters at the start and the end of the string
        String regexGetSymbolAtStartOrEnd = "^[^\\wäöüÄÖÜ]+|[^\\wäöüÄÖÜ]+$";

        List<String> filteredList = new ArrayList<>();

        for (String text : textList) {
            logger.log(Level.FINEST, "Filtering paragraph:\n{0}", text);
            // If the text contains a whitespace char, we need to keep it to split the words later on
            if (text.contains(" ")) {
                logger.log(Level.FINEST, "Paragraph contains multiple words, attempting to remove leading and trailing symbol from each word");
                text = text.replaceAll(regexGetLeadingAndTrailingSymbol, " ");
            } else {
                logger.log(Level.FINEST, "Paragraph contains single word, attempting to remove leading and trailing symbol");
            }
            text = text.replaceAll(regexGetSymbolAtStartOrEnd, "");
            logger.log(Level.FINEST, "Result:\n{0}", text);
            filteredList.add(text);
        }
        logger.log(Level.INFO, "Completed paragraph filtering");
        return filteredList;
    }

    /**
     * Checks if word was indexed 3 times or more and returns a string with the word and the paragraphs where it was indexed.
     *
     * @param wordIndex the word index map
     * @return a formatted string
     */
    private static String createIndexSummary(Map<String, Map<Integer, Integer>> wordIndex) {
        StringBuilder sb = new StringBuilder();
        logger.log(Level.INFO, "Creating index summary");

        for (Map.Entry<String, Map<Integer, Integer>> entry : wordIndex.entrySet()) {
            String word = entry.getKey();
            Set<Integer> paragraphNumbers = wordIndex.get(word).keySet();

            int wordCount = 0;
            for (Integer amount : entry.getValue().values()) {
                wordCount += amount;
            }

            if (wordCount > MIN_AMOUNT_OF_WORDS) {
                sb.append(word).append("\t");
                for (Integer paragraphNumber : paragraphNumbers) {
                    sb.append(paragraphNumber + 1).append(",");
                }
                sb.deleteCharAt(sb.length() - 1); //remove trailing comma
                sb.append("\r\n");
                logger.log(Level.FINEST, "Added word [{0}] to summary", word);
            } else {
                logger.log(Level.FINEST, "Ignoring word [{0}] Reason: word count [{1}] <= [{2}]", new Object[]{word, wordCount, MIN_AMOUNT_OF_WORDS});
            }
        }
        if (sb.isEmpty()) {
            logger.log(Level.WARNING, "No words were found more than {0} times. Returning empty string", MIN_AMOUNT_OF_WORDS);
        } else {
            sb.delete(sb.length() - 2, sb.length());
        }
        logger.log(Level.INFO, "Completed index summary");
        return sb.toString();
    }
}