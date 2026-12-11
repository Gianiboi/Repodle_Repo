function solve(text, index = 0) {
  if (index === text.length) {
    return null;
  }

  const char = text[index];
  if (char >= "A" && char <= "Z") {
    return char;
  }

  return solve(text, index + 1);
}

console.log(solve("abCdE"));

// Example output:
// C
