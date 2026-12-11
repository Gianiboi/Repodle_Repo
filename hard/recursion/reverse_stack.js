function insertAtBottom(items, value) {
  if (items.length === 0) {
    items.push(value);
    return;
  }

  const last = items.pop();
  // Hold this item in the current call until the deeper call returns.
  insertAtBottom(items, value);
  items.push(last);
}

function reverseStack(items) {
  if (items.length === 0) {
    return;
  }

  const value = items.pop();
  reverseStack(items);
  // This call runs only after the smaller array has been processed.
  insertAtBottom(items, value);
}

const items = [4, 9, 2, 7];
reverseStack(items);
console.log(items);

// Example output:
// [ 7, 2, 9, 4 ]
