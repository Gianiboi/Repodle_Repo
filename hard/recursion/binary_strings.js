function stringRecur(size, prefix = "") {
  // Each call adds one character. A full-length prefix ends this branch.
  if (prefix.length === size) {
    return [prefix];
  }

  const result = stringRecur(size, prefix + "0");
  // The second branch depends on the character already at the end.
  if (prefix[prefix.length - 1] !== "1") {
    result.push(...stringRecur(size, prefix + "1"));
  }

  return result;
}

console.log(stringRecur(3));

// Example output:
// [ '000', '001', '010', '100', '101' ]
