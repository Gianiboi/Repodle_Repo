function solve(n) {
  if (n <= 0) {
    return [n];
  }

  return [n, ...solve(n - 5), n];
}

console.log(solve(12));

// Example output:
// [
//   12, 7,  2, -3,
//    2, 7, 12
// ]
