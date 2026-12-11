// Topic: https://www.w3schools.com/js/js_functions.asp
const assert = require("assert");

function toCelsius(fahrenheit) {
  return (5 / 9) * (fahrenheit - 32);
}

assert.strictEqual(toCelsius(32), 0);
assert.strictEqual(toCelsius(212), 100);
assert.strictEqual(toCelsius(-40), -40);
console.log("ok");
