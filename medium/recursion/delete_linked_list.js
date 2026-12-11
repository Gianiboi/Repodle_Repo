// JavaScript program to delete a linked list using recursion
class Node {
    constructor(newData) {
        this.data = newData;
        this.next = null;
    }
}

// Given the head of a list, delete the list 
// using recursion
function deleteList(curr) {

    // Base case: If the list is empty, return
    if (curr === null) {
        return;
    }

    // Recursively delete the next node
    deleteList(curr.next);

    // Delete the current node
    curr = null;
}

// Create a hard-coded linked list:
// 1 -> 2 -> 3 -> 4 -> 5
let head = new Node(1);
head.next = new Node(2);
head.next.next = new Node(3);
head.next.next.next = new Node(4);
head.next.next.next.next = new Node(5);

deleteList(head);
head = null;
console.log("Linked List deleted.");

// Example output:
// Linked List deleted.
