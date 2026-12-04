package ch.zhaw.it.pm2.studysync.tasks;

import ch.zhaw.it.pm2.studysync.grading.GradeStrategy;
import ch.zhaw.it.pm2.studysync.util.ValidationResult;
import com.fasterxml.jackson.annotation.JsonCreator;
import com.fasterxml.jackson.annotation.JsonProperty;

import java.time.Clock;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.Objects;
import java.util.UUID;

/**
 * The PersonalTask class represents a personal task that can be done by the user.
 */
@SuppressWarnings("ClassWithTooManyFields")
public class Task implements Comparable<Task> {

    /**
     * The maximal length of the name of the task.
     */
    private static final int MAX_NAME_LENGTH = 50;
    private String name;
    private Category category;
    private LocalDateTime startDate;
    private LocalDateTime dueDate;
    private LocalDateTime resultDate;
    private GradeStrategy gradeStrategy;
    private LocalDateTime completionDate;
    private Priority priority;
    private UUID taskID;
    private final String author;
    private final LocalDateTime creationDate;

    /**
     * Constructor for a task.
     *
     * @param name          The name of the task.
     * @param category      The category of the task.
     * @param gradeStrategy The grade strategy of the task.
     * @param taskID        The task ID of the task.
     * @param author        The author of the task.
     * @param clock         The clock to use for the creation date.
     */
    public Task(String name, Category category, GradeStrategy gradeStrategy, UUID taskID, String author, Clock clock) {
        setName(name);
        setCategory(category);
        setGradeStrategy(gradeStrategy);
        if (taskID == null) {
            throw new IllegalArgumentException("Task ID cannot be null.");
        }
        this.taskID = taskID;
        Priority defaultPriority = Priority.getDefaultPriority();
        setPriority(defaultPriority);
        if (author == null || author.isEmpty()) {
            throw new IllegalArgumentException("Task author cannot be null or empty.");
        }
        this.author = author;
        creationDate = LocalDateTime.now(clock);
    }

    /**
     * Copy constructor for a task, without validation as the task is already validated.
     * It also copies the references of the fields.
     *
     * @param taskToCopy The task to copy.
     */
    public Task(Task taskToCopy) {
        Objects.requireNonNull(taskToCopy, "Task cannot be null.");
        name = taskToCopy.name;
        category = taskToCopy.category;
        startDate = taskToCopy.startDate;
        dueDate = taskToCopy.dueDate;
        resultDate = taskToCopy.resultDate;
        gradeStrategy = taskToCopy.gradeStrategy;
        completionDate = taskToCopy.completionDate;
        priority = taskToCopy.priority;
        taskID = taskToCopy.taskID;
        author = taskToCopy.author;
        creationDate = taskToCopy.creationDate;
    }

    @JsonCreator
    private Task(@JsonProperty("author") String author,
                 @JsonProperty("creationDate") LocalDateTime creationDate) {
        this.author = author;
        this.creationDate = creationDate;
    }

    /**
     * Setter for the Name.
     *
     * @param name The name of the task.
     */
    public void setName(String name) {
        ValidationResult validationResult = validateName(name);
        if (validationResult.isValid()) {
            this.name = name;
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * Checks if the name is valid.
     *
     * @param name The name of the task.
     * @return ValidationResult result of the validation
     */
    public static ValidationResult validateName(String name) {
        ValidationResult validationResult;
        if (name == null) {
            validationResult = new ValidationResult(false, "Name cannot be null.");
        } else if (name.isEmpty()) {
            validationResult = new ValidationResult(false, "Name cannot be empty.");
        } else if (name.length() > MAX_NAME_LENGTH) {
            validationResult = new ValidationResult(false,
                    "Name is too long. Maximum length is " + MAX_NAME_LENGTH + " characters.");
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }

    /**
     * Getter for the Name.
     *
     * @return The name of the task.
     */
    public String getName() {
        return name;
    }

    /**
     * Setter for the Category.
     *
     * @param category The category of the task.
     */
    public void setCategory(Category category) {
        if (category == null) {
            throw new NullPointerException("Category cannot be null");
        }
        this.category = category;
    }

    /**
     * Getter for the Category.
     *
     * @return The category of the task.
     */
    public Category getCategory() {
        return category;
    }

    /**
     * Setter for the Start Date.
     *
     * @param startDate The start date of the task.
     */
    public void setStartDate(LocalDateTime startDate) {
        ValidationResult validationResult = validateStartDate(startDate, dueDate);
        if (validationResult.isValid()) {
            this.startDate = roundToNearestFiveMinutes(startDate);
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * Checks if the start date is valid.
     *
     * @param startDate The start date of the task.
     * @param dueDate   The due date of the task.
     * @return ValidationResult of the validation
     */
    public static ValidationResult validateStartDate(LocalDateTime startDate, LocalDateTime dueDate) {
        ValidationResult validationResult;
        if (startDate != null && dueDate != null && startDate.isAfter(dueDate)) {
            validationResult = new ValidationResult(false, "Start date cannot be after due date.");
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }

    /**
     * Getter for the Start Date.
     *
     * @return The start date of the task.
     */
    public LocalDateTime getStartDate() {
        return startDate;
    }

    /**
     * Setter for the Due Date.
     *
     * @param dueDate The due date of the task.
     */
    public void setDueDate(LocalDateTime dueDate) {
        ValidationResult validationResult = validateDueDate(startDate, dueDate, resultDate);
        if (validationResult.isValid()) {
            this.dueDate = roundToNearestFiveMinutes(dueDate);
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * Checks if the due date is valid.
     *
     * @param startDate  The start date of the task.
     * @param dueDate    The due date of the task.
     * @param resultDate The result date of the task.
     * @return ValidationResult of the validation
     */
    @SuppressWarnings("MethodWithMoreThanThreeNegations") // Increases readability for dates
    public static ValidationResult validateDueDate(LocalDateTime startDate,
                                                   LocalDateTime dueDate,
                                                   LocalDateTime resultDate) {
        ValidationResult validationResult;
        if (startDate != null && dueDate != null && dueDate.isBefore(startDate)) {
            validationResult = new ValidationResult(false, "Due date cannot be before start date.");
        } else if (resultDate != null && dueDate != null && dueDate.isAfter(resultDate)) {
            validationResult = new ValidationResult(false, "Due date cannot be after result date.");
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }

    /**
     * Getter for the Due Date.
     *
     * @return The due date of the task.
     */
    public LocalDateTime getDueDate() {
        return dueDate;
    }

    /**
     * Setter for the Result Date.
     *
     * @param resultDate The result date of the task.
     */
    public void setResultDate(LocalDateTime resultDate) {
        ValidationResult validationResult = validateResultDate(resultDate, dueDate);
        if (validationResult.isValid()) {
            this.resultDate = resultDate;
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * Checks if the result date is valid.
     *
     * @param resultDate The start date of the task.
     * @param dueDate    The due date of the task.
     * @return ValidationResult of the validation
     */
    public static ValidationResult validateResultDate(LocalDateTime resultDate, LocalDateTime dueDate) {
        ValidationResult validationResult;
        if (resultDate != null && dueDate != null && resultDate.isBefore(dueDate)) {
            validationResult = new ValidationResult(false, "Result date cannot be before due date.");
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }

    /**
     * Getter for the Result Date.
     *
     * @return The result date of the task.
     */
    public LocalDateTime getResultDate() {
        return resultDate;
    }

    /**
     * Setter for the Grade Strategy.
     *
     * @param gradeStrategy The grade strategy of the task.
     */
    public void setGradeStrategy(GradeStrategy gradeStrategy) {
        if (gradeStrategy == null) {
            throw new NullPointerException("Grade strategy cannot be null.");
        }
        this.gradeStrategy = gradeStrategy;
    }

    /**
     * Getter for the Grade Strategy.
     *
     * @return The grade strategy of the task.
     */
    public GradeStrategy getGradeStrategy() {
        return gradeStrategy;
    }

    /**
     * Getter for the Task ID.
     *
     * @return The task ID of the task.
     */
    public UUID getTaskID() {
        return taskID;
    }

    /**
     * Rounds the given dateTime to the nearest five minutes.
     *
     * @param dateTime The dateTime to round.
     * @return The rounded dateTime.
     */
    private static LocalDateTime roundToNearestFiveMinutes(LocalDateTime dateTime) {
        LocalDateTime roundedDateTime = null;
        if (dateTime != null) {
            int minutes = dateTime.getMinute();
            int roundedMinutes = (minutes / 5) * 5;
            roundedDateTime = dateTime.withMinute(roundedMinutes).withSecond(0).withNano(0);
        }
        return roundedDateTime;
    }

    /**
     * Setter for the completion date.
     *
     * @param completionDate The completion date of the task.
     */
    public void setCompletionDate(LocalDateTime completionDate) {
        ValidationResult validationResult = validateCompletionDate(completionDate, startDate);
        if (validationResult.isValid()) {
            this.completionDate = completionDate;
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * Checks if the completion date is valid.
     *
     * @param completionDate The completion date of the task.
     * @param startDate      The start date of the task.
     * @return ValidationResult of the completion date.
     */
    private static ValidationResult validateCompletionDate(LocalDateTime completionDate, LocalDateTime startDate) {
        ValidationResult validationResult;
        if (completionDate != null && startDate != null && completionDate.isBefore(startDate)) {
            validationResult = new ValidationResult(false, "Completion date cannot be before the start date");
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }

    /**
     * Checks if the completion date is valid.
     *
     * @param completionDate The completion date of the task.
     * @param startDate      The start date of the task.
     * @return ValidationResult of the completion date.
     */
    @SuppressWarnings("NestedMethodCall") // increases readability for dates
    public static ValidationResult validateCompletionDate(LocalDate completionDate, LocalDate startDate) {
        ValidationResult validationResult;
        if (startDate == null || completionDate == null) {
            validationResult = new ValidationResult(true, null);
        } else {
            validationResult = validateCompletionDate(completionDate.atStartOfDay(), startDate.atStartOfDay());
        }
        return validationResult;
    }

    /**
     * Getter for the completion date.
     *
     * @return The completion date of the task.
     */
    public LocalDateTime getCompletionDate() {
        return completionDate;
    }

    /**
     * Setter for the priority.
     *
     * @param priority The priority of the task.
     */
    public void setPriority(Priority priority) {
        if (priority == null) {
            throw new IllegalArgumentException("Priority cannot be null");
        }
        this.priority = priority;
    }

    /**
     * Getter for the priority.
     *
     * @return The priority of the task.
     */
    public Priority getPriority() {
        return priority;
    }

    /**
     * Getter for the creation date.
     *
     * @return The creation date.
     */
    public LocalDateTime getCreationDate() {
        return creationDate;
    }

    /**
     * Getter for the task author.
     *
     * @return The task author.
     */
    public String getAuthor() {
        return author;
    }

    @Override
    public boolean equals(Object comparedObject) {
        return comparedObject instanceof Task taskObject
                && taskObject.taskID.equals(taskID);
    }

    @Override
    public int hashCode() {
        return taskID.hashCode();
    }

    @Override
    public int compareTo(Task o) {
        return String.CASE_INSENSITIVE_ORDER.compare(name, o.name);
    }

}