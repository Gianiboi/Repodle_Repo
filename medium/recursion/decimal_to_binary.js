function solve(n) {
  if (n < 2) {
    return String(n);
  }

  return solve(Math.floor(n / 2)) + String(n % 2);
}

console.log(solve(13));

// Example output:
// 1101
