package ch.zhaw.it.pm2.studysync.grading;

import ch.zhaw.it.pm2.studysync.util.ValidationResult;
import com.fasterxml.jackson.annotation.JsonIgnore;
import com.fasterxml.jackson.annotation.JsonPropertyOrder;

/**
 * This class is a GradeStrategy that does not work with grades but with points. The method getGrade returns the grade
 * from following formula: (points/maxpoints) * 5 + 1.
 */
// JSON property order for serialization, else when deserializing we first try to set the points and then the maxPoints
// which does not work because we do some input checking
@JsonPropertyOrder({"maxPoints", "points"})
public class GradeStrategyPoints implements GradeStrategy {
    private double points;
    private double maxPoints;

    /**
     * This constructor sets the points and maxPoints of the task.
     *
     * @param points    The points of the task, lower than maxPoints.
     * @param maxPoints The maxPoints of the task.
     */
    public GradeStrategyPoints(double points, double maxPoints) {
        if (0.0 >= maxPoints || 0.0 > points || points > maxPoints) {
            throw new IllegalArgumentException(
                    "Invalid constructor arguments: points=" + points + ", maxPoints=" + maxPoints);
        }
        this.points = points;
        this.maxPoints = maxPoints;
    }

    /**
     * This constructor is used by Jackson to deserialize the object.
     */
    @SuppressWarnings("unused")
    private GradeStrategyPoints() {
    }

    /**
     * This method returns the grade of the task.
     * Calculated as follows: (points/maxpoints) * 5 + 1
     *
     * @return The grade of the task.
     */
    @Override
    public double getGrade() {
        return calculateGrade(points, maxPoints);
    }

    /**
     * This method returns the grade of the task.
     *
     * @param points    The points of the task.
     * @param maxPoints The maxPoints of the task.
     * @return The grade of the task.
     */
    @SuppressWarnings("MagicNumber")
    public static double calculateGrade(double points, double maxPoints) {
        return (points / maxPoints) * 5.0 + 1.0;
    }

    /**
     * This method sets the grade of the task. In this case, it throws an exception.
     *
     * @param grade A grade that is not used in this case.
     */
    @Override
    @JsonIgnore
    public void setGrade(double grade) {
        throw new UnsupportedOperationException("This strategy does not support grade.");
    }

    /**
     * This method returns the points of the task.
     *
     * @return The points of the task.
     */
    public double getPoints() {
        return points;
    }

    /**
     * This method sets the points of the task. They can't be higher than maxPoints.
     *
     * @param points The points of the task.
     */
    public void setPoints(double points) {
        ValidationResult validationResult = validatePoints(points, maxPoints);
        if (validationResult.isValid()) {
            this.points = points;
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * This method checks if the points are valid. They can't be lower than 0 or higher than maxPoints.
     *
     * @param points    The points to check.
     * @param maxPoints The maxPoints of the task.
     * @return ValidationResult of the points
     */
    public static ValidationResult validatePoints(double points, double maxPoints) {
        ValidationResult validationResult;
        if (points < 0.0 || points > maxPoints) {
            validationResult = new ValidationResult(false,
                    "Cannot set points to " + points + ". " + "points must be in [0.0, " + maxPoints + "]");
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }

    /**
     * This method returns the maxPoints of the task.
     *
     * @return The maxPoints of the task.
     */
    public double getMaxPoints() {
        return maxPoints;
    }

    /**
     * This method sets the maxPoints of the task. They can't be lower than 0 or the already set points.
     *
     * @param maxPoints The maxPoints of the task.
     */
    public void setMaxPoints(double maxPoints) {
        ValidationResult validationResult = validateMaxPoints(points, maxPoints);
        if (validationResult.isValid()) {
            this.maxPoints = maxPoints;
        } else {
            String errorMessage = validationResult.errorMessage();
            throw new IllegalArgumentException(errorMessage);
        }
    }

    /**
     * This method checks if the maxPoints are valid. They can't be lower than 0 or lower than points.
     *
     * @param points    The points of the task.
     * @param maxPoints The maxPoints of the task.
     * @return ValidationResult of the maxPoints
     */
    public static ValidationResult validateMaxPoints(double points, double maxPoints) {
        ValidationResult validationResult;
        if (maxPoints <= 0.0 || maxPoints < points) {
            validationResult = new ValidationResult(false,
                    "Cannot set maxPoints to " + maxPoints + ". " + "maxPoints must be > 0.0 and >= " + points);
        } else {
            validationResult = new ValidationResult(true, null);
        }
        return validationResult;
    }
}