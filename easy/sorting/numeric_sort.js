// Topic: https://www.w3schools.com/js/js_array_sort.asp
const assert = require("assert");

function sortAscending(numbers) {
  return [...numbers].sort((a, b) => a - b);
}

function sortDescending(numbers) {
  return [...numbers].sort((a, b) => b - a);
}

const points = [40, 100, 1, 5, 25, 10];
assert.deepStrictEqual(sortAscending(points), [1, 5, 10, 25, 40, 100]);
assert.deepStrictEqual(sortDescending(points), [100, 40, 25, 10, 5, 1]);
assert.deepStrictEqual(points, [40, 100, 1, 5, 25, 10]);
console.log("ok");
