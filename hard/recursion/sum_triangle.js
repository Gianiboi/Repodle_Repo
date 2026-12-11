function printTriangle(row) {
  if (row.length <= 1) {
    return row.length === 0 ? [] : [row];
  }

  const next = [];
  // Neighboring pairs overlap, so each call works with one fewer value.
  for (let i = 1; i < row.length; i++) {
    next.push(row[i - 1] + row[i]);
  }

  // The current row comes after everything returned by the deeper call.
  return [...printTriangle(next), row];
}

console.log(printTriangle([2, 5, -1, 3]));

// Example output:
// [ [ 17 ], [ 11, 6 ], [ 7, 4, 2 ], [ 2, 5, -1, 3 ] ]
