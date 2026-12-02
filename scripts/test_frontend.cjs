const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const elements = {};
for (const [id, value] of Object.entries({
  'emi-car': '', 'emi-price': '1500000', 'emi-down': '300000',
  'emi-rate': '9.5', 'emi-years': '5', 'emi-calculate': '', 'emi-result': '',
})) {
  elements[id] = {
    value, innerHTML: '', listeners: {},
    addEventListener(event, callback) { this.listeners[event] = callback; },
  };
}
vm.runInNewContext(fs.readFileSync('autodrive/static/js/autodrive.js', 'utf8'), {
  document: {
    querySelectorAll: () => [], querySelector: () => null,
    getElementById: (id) => elements[id],
  },
  Intl, URL,
});
const calculate = elements['emi-calculate'].listeners.click;
calculate();
assert.match(elements['emi-result'].innerHTML, /₹25,202/);
elements['emi-rate'].value = '0';
calculate();
assert.match(elements['emi-result'].innerHTML, /₹20,000/);
for (const [id, value] of [
  ['emi-rate', 'Infinity'], ['emi-rate', '-1'], ['emi-price', 'NaN'],
  ['emi-down', '1500000'], ['emi-years', '0'],
]) {
  const previous = elements[id].value;
  elements[id].value = value;
  calculate();
  assert.match(elements['emi-result'].innerHTML, /CHECK YOUR INPUTS/);
  elements[id].value = previous;
}
elements['emi-car'].value = '1700000';
elements['emi-car'].listeners.change();
assert.equal(elements['emi-price'].value, '1700000');
console.log('Finance estimator: standard EMI, zero interest, invalid inputs and vehicle selection passed.');
