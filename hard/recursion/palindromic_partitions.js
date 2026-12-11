function palinParts(text) {
  if (text.length === 0) {
    // There is one way to finish an empty suffix: add no more pieces.
    return [[]];
  }

  const result = [];
  for (let end = 1; end <= text.length; end++) {
    // Try one prefix at a time before recursing on the remaining text.
    const part = text.slice(0, end);
    if (part !== [...part].reverse().join("")) {
      continue;
    }

    for (const rest of palinParts(text.slice(end))) {
      result.push([part, ...rest]);
    }
  }

  return result;
}

console.log(palinParts("aaba"));

// Example output:
// [ [ 'a', 'a', 'b', 'a' ], [ 'a', 'aba' ], [ 'aa', 'b', 'a' ] ]
