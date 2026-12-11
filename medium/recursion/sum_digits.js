function solve(n) {
  if (n < 10) {
    return n;
  }

  return (n % 10) + solve(Math.floor(n / 10));
}

console.log(solve(4072));

// Example output:
// 13
