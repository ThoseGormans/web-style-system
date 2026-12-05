import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import vm from 'node:vm';

const collector = await readFile(new URL('../skills/web-style-system/scripts/collect-dom.js', import.meta.url), 'utf8');

function fixture(count = 2) {
  const html = { nodeType: 1, tagName: 'HTML' };
  const body = { nodeType: 1, tagName: 'BODY', parentElement: html, children: [] };
  html.children = [body];
  const elements = Array.from({ length: count }, (_, index) => ({
    nodeType: 1,
    tagName: index === 0 ? 'H1' : 'INPUT',
    parentElement: body,
    value: 'PRIVATE_INPUT_VALUE',
    textContent: 'PRIVATE_CUSTOMER_NAME',
    disabled: false,
    labels: [],
    getAttribute(name) { return ({ 'aria-label': 'PRIVATE_ACCOUNT_LABEL', type: 'text' })[name] ?? null; },
    hasAttribute() { return false; },
    getBoundingClientRect() { return { x: 0.5, y: index * 30, width: 120.25, height: 24 }; }
  }));
  body.children = elements;
  const document = { documentElement: html, querySelectorAll: () => elements };
  Object.defineProperty(document, 'cookie', { get() { throw new Error('Cookie access is forbidden'); } });
  const forbidden = () => { throw new Error('External requests or credential access are forbidden'); };
  const window = { innerWidth: 1440, innerHeight: 900, scrollX: 0, scrollY: 17.5, devicePixelRatio: 2 };
  for (const key of ['location', 'localStorage', 'sessionStorage']) Object.defineProperty(window, key, { get: forbidden });
  return vm.createContext({ document, window, getComputedStyle: () => ({ display: 'block', visibility: 'visible', getPropertyValue: () => '16px' }), fetch: forbidden, XMLHttpRequest: forbidden });
}

test('DOM sampler captures structure without leaking text, field values, labels, or credentials', () => {
  const result = vm.runInContext(collector, fixture());
  assert.equal(result.captured, 2);
  assert.equal(result.components[0].selector, 'html > body:nth-of-type(1) > h1:nth-of-type(1)');
  assert.equal(result.components[1].inputType, 'text');
  assert.equal(result.components[1].accessibleNamePresent, true);
  assert.equal(result.scroll.y, 17.5);
  assert.equal(result.pixelRatio, 2);
  assert.equal(result.components[0].bounds.width, 120.25);
  assert.doesNotMatch(JSON.stringify(result), /PRIVATE_/);
  assert.equal(result.truncated, false);
});

test('large pages explicitly report truncated sampling', () => {
  const result = vm.runInContext(collector, fixture(502));
  assert.equal(result.scanned, 502);
  assert.equal(result.captured, 500);
  assert.equal(result.truncated, true);
});
