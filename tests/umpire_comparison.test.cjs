const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

for (const folder of ['web', 'docs']) {
  test(folder + ' compares seasons, missing metrics and outdated requests', async () => {
    const html = fs.readFileSync(path.join(__dirname, '..', folder, 'index.html'), 'utf8');
    const script = html.split('<script>\nconst $')[1].split('(async function init()')[0];
    const nodes = new Map();
    class Element {
      children = [];
      appendChild(child) { this.children.push(child); return child; }
      replaceChildren(...children) { this.children = children; }
      createCaption() { return this.appendChild(new Element()); }
      createTHead() { return this.appendChild(new Element()); }
      createTBody() { return this.appendChild(new Element()); }
      insertRow() { return this.appendChild(new Element()); }
    }
    const document = {
      createElement: () => new Element(),
      getElementById(id) {
        if (!nodes.has(id)) nodes.set(id, new Element());
        return nodes.get(id);
      }
    };
    const row = (id, accuracy) => ({ umpire_id: id, umpire: 'Umpire ' + id, accuracy });
    const roster = [row(1, 0.94), row(2, 0.92)];
    const histories = [
      { history: [{ season: 2025, accuracy: 0.94 }, { season: 2023, accuracy: 0.91 }] },
      { history: [{ season: 2025, accuracy: 0.92 }] }
    ];
    const pending = [];
    const context = vm.createContext({ document, window: {}, roster, pending });
    vm.runInContext('const $' + script, context);
    vm.runInContext('rows = roster; get = () => new Promise((resolve, reject) => pending.push({ resolve, reject }));', context);
    const node = id => document.getElementById(id);
    node('compareA').value = '1';
    node('compareB').value = '2';
    const old = context.compareUmpires();
    const current = context.compareUmpires();
    pending[2].resolve(histories[0]);
    pending[3].resolve(histories[1]);
    await current;
    const tableRows = id => node(id).children[0].children[2].children.map(tr => tr.children.map(td => td.textContent));
    assert.deepEqual(tableRows('compareMetrics')[2], ['Accuracy', '94.0%', '92.0%', '+2.0 pp']);
    assert.deepEqual(tableRows('compareMetrics')[3], ['Accuracy on close pitches', '–', '–', '–']);
    assert.deepEqual(tableRows('compareHistory')[1], [2023, '91.0%', '–', '–']);
    pending[0].reject(new Error('late failure'));
    pending[1].resolve(histories[1]);
    await old;
    assert.equal(node('compareStatus').textContent, '');
    node('compareB').value = '1';
    await context.compareUmpires();
    assert.equal(node('compareMetrics').hidden, true);
    assert.match(node('compareStatus').textContent, /different/);
  });
}
