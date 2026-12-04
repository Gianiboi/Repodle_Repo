package ch.zhaw.it.pm2.studysync.tasks;

import ch.zhaw.it.pm2.studysync.util.TaskObserver;

import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;

/**
 * This class stores all tasks that can be used.
 */
public class TaskHandler {

    private final ArrayList<Task> tasks;
    private final List<TaskObserver> observers = new ArrayList<>();

    /**
     * Constructor of the TaskHandler.
     */
    public TaskHandler() {
        tasks = new ArrayList<>();
    }

    /**
     * This method is responsible for adding a task to the task list.
     *
     * @param task the task to be added
     * @throws IllegalStateException when a duplicate id is used
     */
    public void addTask(Task task) {
        Objects.requireNonNull(task);

        if (tasks.contains(task)) {
            String taskName = task.getName();
            throw new IllegalStateException("Task already exists: " + taskName);
        } else {
            tasks.add(task);
            notifyObservers();
        }
    }

    /**
     * This method is responsible for removing a task from the task list.
     *
     * @param taskID the ID of the task to be removed
     */
    public void removeTask(UUID taskID) {
        tasks.removeIf(task -> task.getTaskID().equals(taskID));
        notifyObservers();
    }

    /**
     * This method is responsible for generating a new unique ID for a task.
     *
     * @return a new unique ID
     */
    public UUID getNewID() {
        return UUID.randomUUID();
    }

    /**
     * This method is responsible for reading a task in the task list.
     *
     * @param taskID the ID of the task to be read
     * @return the task if found, otherwise an empty Optional
     */
    public Optional<Task> getTask(UUID taskID) {
        Optional<Task> task = Optional.empty();
        for (Task currentTask : tasks) {
            if (currentTask.getTaskID().equals(taskID)) {
                task = Optional.of(currentTask);
            }
        }
        return task;
    }

    /**
     * Returns a list of all tasks in the task list.
     *
     * @return List of all tasks
     */
    public List<Task> getTasks() {
        return new ArrayList<>(tasks);
    }

    /**
     * Adds an observer that will be notified when the task list changes.
     *
     * @param observer The observer to be added
     */
    public void addObserver(TaskObserver observer) {
        if (observer == null) {
            throw new IllegalArgumentException("Observer cannot be null");
        } else {
            observers.add(observer);
        }
    }

    /**
     * Notifies all observers about changes in the task list.
     */
    public void notifyObservers() {
        List<Task> tasksCopy = new ArrayList<>(tasks);
        for (TaskObserver observer : observers) {
            observer.onTasksChanged(tasksCopy);
        }
    }
}