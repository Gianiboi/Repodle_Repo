function solve(values, index = 0) {
  if (index + 1 >= values.length) {
    return values[index];
  }

  const next = solve(values, index + 1);
  return values[index] > next ? values[index] : next;
}

console.log(solve([-6, -2, -8, -4]));

// Example output:
// -2
