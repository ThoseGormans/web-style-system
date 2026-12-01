import { readFile, mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { validateCatalog } from './catalog.mjs';

const modes = ['audit', 'propose', 'build', 'align', 'verify'];
const decisions = ['Proposed', 'Approved', 'Deferred', 'Rejected', 'Changed'];
const forbiddenKeys = /^(password|passwd|secret|credentials?|authorization|cookies?|access[_-]?token|refresh[_-]?token|id[_-]?token|session[_-]?(cookie|token|storage)|storageState)$/i;
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const text = value => typeof value === 'string' && value.trim().length > 0;
const iso = value => text(value) && /^\d{4}-\d\d-\d\dT/.test(value) && !Number.isNaN(Date.parse(value));
const viewport = value => object(value) && Number.isInteger(value.width) && value.width > 0 && Number.isInteger(value.height) && value.height > 0;

export function safeUrl(value) {
  try {
    if (typeof value !== 'string' || /[\u0000-\u0020]/.test(value)) return null;
    const url = new URL(value);
    if (!['http:', 'https:'].includes(url.protocol) || url.username || url.password || url.search || url.hash) return null;
    return url;
  } catch { return null; }
}

export function safeRelativePath(value) {
  return text(value) && !/[\u0000-\u001f]/.test(value) && !/^(?:[a-z][a-z\d+.-]*:|[\\/])/i.test(value)
    && !value.replaceAll('\\', '/').split('/').some(part => part === '..');
}

export function urlInScope(value, scope) {
  const url = safeUrl(value);
  return Boolean(url && Array.isArray(scope?.allowedOrigins) && scope.allowedOrigins.includes(url.origin)
    && Array.isArray(scope.pathPrefixes) && scope.pathPrefixes.some(prefix => {
      if (typeof prefix !== 'string' || !prefix.startsWith('/')) return false;
      const base = prefix === '/' ? '/' : prefix.replace(/\/+$/, '');
      return base === '/' || url.pathname === base || url.pathname.startsWith(`${base}/`);
    }));
}

export function createPack(name, siteUrl) {
  const url = safeUrl(siteUrl);
  if (!text(name)) throw new Error('A non-empty project name is required.');
  if (!url) throw new Error('Use a plain http(s) URL without credentials, query parameters, or fragments.');
  return {
    schemaVersion: '1.0',
    project: { name: name.trim(), url: url.href, brandBasis: 'Not supplied; observed branding is evidence, not approval.', referenceStatus: 'missing' },
    scope: { allowedOrigins: [url.origin], pathPrefixes: ['/'], pageLimit: 50, roles: ['standard'], viewports: [{ width: 1440, height: 900 }, { width: 1024, height: 768 }, { width: 390, height: 844 }] },
    pages: [], components: [], decisions: [], tokens: {}, comparisons: [], checks: [],
    acceptance: { status: 'pending' },
    meta: { mode: 'audit', source: 'manual', createdAt: new Date().toISOString() },
  };
}

export async function readPack(file) {
  return JSON.parse(await readFile(file, 'utf8'));
}

export async function writeNewPack(outDir, pack) {
  const errors = validatePack(pack);
  if (errors.length) throw new Error(errors.join('\n'));
  await mkdir(outDir, { recursive: true });
  const target = path.join(outDir, 'inventory.json');
  await writeFile(target, `${JSON.stringify(pack, null, 2)}\n`, { encoding: 'utf8', flag: 'wx' });
  return target;
}

export function validatePack(pack, { forApply = false } = {}) {
  const errors = [];
  const add = (condition, message) => { if (!condition) errors.push(message); };
  if (!object(pack)) return ['Inventory must be a JSON object.'];
  add(pack.schemaVersion === '1.0', 'schemaVersion must be 1.0.');
  add(object(pack.project), 'project must be an object.');
  add(text(pack.project?.name), 'project.name is required.');
  add(Boolean(safeUrl(pack.project?.url)), 'project.url must be a plain http(s) URL without credentials, query parameters, or fragments.');
  add(text(pack.project?.brandBasis), 'project.brandBasis must explain the branding source or missing input.');
  add(['missing', 'supplied', 'approved'].includes(pack.project?.referenceStatus), 'project.referenceStatus is invalid.');
  add(object(pack.scope), 'scope must be an object.');
  const scope = object(pack.scope) ? pack.scope : {};
  add(Array.isArray(scope.allowedOrigins) && scope.allowedOrigins.length > 0 && scope.allowedOrigins.every(value => {
    const url = safeUrl(value); return url && url.origin === value;
  }), 'scope.allowedOrigins must contain plain http(s) origins.');
  add(Array.isArray(scope.pathPrefixes) && scope.pathPrefixes.length > 0 && scope.pathPrefixes.every(value => text(value) && value.startsWith('/') && !/[?#]/.test(value) && !value.split('/').includes('..')), 'scope.pathPrefixes must contain absolute path prefixes without query strings or traversal.');
  add(Number.isInteger(scope.pageLimit) && scope.pageLimit > 0, 'scope.pageLimit must be a positive integer.');
  add(Array.isArray(scope.roles) && scope.roles.length > 0 && scope.roles.every(text), 'scope.roles must contain at least one role.');
  add(Array.isArray(scope.viewports) && scope.viewports.length > 0 && scope.viewports.every(viewport), 'scope.viewports must contain positive integer widths and heights.');
  if (safeUrl(pack.project?.url)) add(urlInScope(pack.project.url, scope), 'project.url is outside the declared scope.');
  for (const key of ['pages', 'components', 'decisions', 'comparisons', 'checks']) add(Array.isArray(pack[key]), `${key} must be an array.`);
  add(object(pack.tokens), 'tokens must be an object.');
  const pages = Array.isArray(pack.pages) ? pack.pages : [];
  const components = Array.isArray(pack.components) ? pack.components : [];
  const choices = Array.isArray(pack.decisions) ? pack.decisions : [];
  const comparisons = Array.isArray(pack.comparisons) ? pack.comparisons : [];
  const checks = Array.isArray(pack.checks) ? pack.checks : [];
  function ids(items, kind) {
    const seen = new Set();
    items.forEach((item, i) => {
      add(object(item), `${kind}[${i}] must be an object.`);
      add(text(item?.id), `${kind}[${i}].id is required.`);
      if (text(item?.id)) { add(!seen.has(item.id), `Duplicate ${kind} id: ${item.id}.`); seen.add(item.id); }
    });
    return seen;
  }
  const pageIds = ids(pages, 'pages');
  const componentIds = ids(components, 'components');
  const decisionIds = ids(choices, 'decisions');
  ids(comparisons, 'comparisons');
  function evidence(items, label) {
    add(Array.isArray(items), `${label} must be an array.`);
    if (!Array.isArray(items)) return;
    items.forEach((entry, index) => {
      add(object(entry), `${label}[${index}] must be an object.`);
      if (entry?.pageId !== undefined) add(pageIds.has(entry.pageId), `${label}[${index}] references an unknown page.`);
      if (entry?.screenshot !== undefined) add(safeRelativePath(entry.screenshot), `${label}[${index}].screenshot must be a local relative path.`);
      add(text(entry?.note) || text(entry?.selector) || text(entry?.screenshot), `${label}[${index}] needs a note, selector, or screenshot.`);
    });
  }
  pages.forEach((page, i) => {
    if (!object(page)) return;
    const key = `pages[${i}]`;
    add(urlInScope(page.url, scope), `${key}.url is invalid or outside the declared scope.`);
    for (const field of ['pageType', 'role', 'theme', 'state']) add(text(page[field]), `${key}.${field} is required.`);
    add(Array.isArray(scope.roles) && scope.roles.includes(page.role), `${key}.role is outside the declared role list.`);
    add(viewport(page.viewport), `${key}.viewport is invalid.`);
    add(['captured', 'not-captured'].includes(page.status), `${key}.status is invalid.`);
    if (page.status === 'not-captured') add(text(page.reason), `${key} needs a reason when not captured.`);
    evidence(page.evidence, `${key}.evidence`);
  });
  components.forEach((component, i) => {
    if (!object(component)) return;
    const key = `components[${i}]`;
    for (const field of ['kind', 'purpose', 'selector']) add(text(component[field]), `${key}.${field} is required.`);
    add(Array.isArray(component.pageIds) && component.pageIds.every(id => pageIds.has(id)), `${key}.pageIds references an unknown page or is not an array.`);
    for (const field of ['observed', 'proposed']) {
      add(object(component[field]) && text(component[field].summary) && object(component[field].styles), `${key}.${field} needs summary and styles.`);
      if (object(component[field]?.styles)) add(Object.values(component[field].styles).every(value => typeof value === 'string' || (typeof value === 'number' && Number.isFinite(value))), `${key}.${field}.styles values must be strings or finite numbers.`);
    }
    add(Array.isArray(component.states), `${key}.states must be an array.`);
    if (Array.isArray(component.states)) component.states.forEach((state, index) => {
      add(text(state?.name) && ['captured', 'not-captured'].includes(state?.status), `${key}.states[${index}] is invalid.`);
      if (state?.status === 'not-captured') add(text(state.reason), `${key}.states[${index}] needs a reason when not captured.`);
    });
    evidence(component.evidence, `${key}.evidence`);
    if (component.decisionId !== undefined) add(decisionIds.has(component.decisionId), `${key}.decisionId references an unknown decision.`);
  });
  choices.forEach((decision, i) => {
    if (!object(decision)) return;
    const key = `decisions[${i}]`;
    add(decisions.includes(decision.status), `${key}.status is invalid.`);
    add(text(decision.summary) && text(decision.rationale), `${key} needs summary and rationale.`);
    add(Array.isArray(decision.componentIds) && decision.componentIds.every(id => componentIds.has(id)), `${key}.componentIds references an unknown component or is not an array.`);
    if (['Approved', 'Deferred'].includes(decision.status)) add(text(decision.approvedBy) && iso(decision.approvedAt), `${key} needs approvedBy and an ISO approvedAt for approval or deferral.`);
  });
  if (object(pack.tokens)) Object.entries(pack.tokens).forEach(([name, token]) => {
    add(/^--[a-z][a-z0-9-]*$/.test(name), `Invalid CSS token name: ${name}.`);
    add(object(token) && (text(token.value) || typeof token.value === 'number') && ['Proposed', 'Approved'].includes(token.status), `Token ${name} needs a value and valid status.`);
    evidence(token?.evidence, `tokens.${name}.evidence`);
  });
  comparisons.forEach((comparison, i) => {
    if (!object(comparison)) return;
    const key = `comparisons[${i}]`;
    for (const field of ['reference', 'implementation']) add(object(comparison[field]) && safeRelativePath(comparison[field].path) && text(comparison[field].label), `${key}.${field} needs a local relative path and label.`);
    add(viewport(comparison.viewport), `${key}.viewport is invalid.`);
    add(text(comparison.state) && text(comparison.scroll), `${key} needs state and scroll conditions.`);
    add(['not-reviewed', 'mismatch', 'accepted'].includes(comparison.verdict), `${key}.verdict is invalid.`);
    add(typeof comparison.notes === 'string', `${key}.notes must be a string.`);
  });
  const checkNames = new Set();
  checks.forEach((check, i) => {
    add(text(check?.name) && ['pass', 'fail', 'not-run'].includes(check?.status) && text(check?.detail), `checks[${i}] needs name, status, and detail.`);
    if (text(check?.name)) { add(!checkNames.has(check.name), `Duplicate check name: ${check.name}.`); checkNames.add(check.name); }
  });
  add(object(pack.acceptance) && ['pending', 'accepted', 'changes-requested'].includes(pack.acceptance.status), 'acceptance.status is invalid.');
  if (pack.acceptance?.status === 'accepted') add(text(pack.acceptance.by) && iso(pack.acceptance.at), 'Accepted results need a person and ISO acceptance time.');
  add(object(pack.meta) && modes.includes(pack.meta.mode) && ['fixture', 'live', 'manual'].includes(pack.meta.source) && iso(pack.meta.createdAt), 'meta needs a valid mode, source, and ISO createdAt.');
  if (pack.catalog !== undefined) errors.push(...validateCatalog(pack.catalog, { pageIds, decisionIds, forApply }));
  function scan(value, key = 'inventory') {
    if (Array.isArray(value)) value.forEach((entry, index) => scan(entry, `${key}[${index}]`));
    else if (object(value)) Object.entries(value).forEach(([name, entry]) => {
      add(!forbiddenKeys.test(name), `Sensitive structured field is forbidden: ${key}.${name}.`);
      scan(entry, `${key}.${name}`);
    });
    else if (typeof value === 'string') {
      add(!/(?:https?:\/\/)[^\s/]+:[^\s/@]+@/i.test(value), `Credential-bearing URL is forbidden at ${key}.`);
      add(!/\b(?:password|passwd|access_token|refresh_token|id_token)\s*[:=]\s*\S+/i.test(value), `Possible credential value at ${key}.`);
      add(!/\bBearer\s+[A-Za-z0-9._~+\/-]{8,}/i.test(value), `Possible authorization token at ${key}.`);
      add(!/\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b/.test(value), `Possible GitHub token at ${key}.`);
    }
  }
  scan(pack);
  if (forApply) {
    add(pack.meta?.source !== 'fixture', 'Apply cannot use synthetic fixture observations as application evidence.');
    add(pack.project?.referenceStatus === 'approved', 'Apply requires an approved reference and visual specification.');
    add(choices.length > 0, 'Apply requires recorded style decisions.');
    add(components.length > 0, 'Apply requires a non-empty component catalog.');
    const capturedPages = new Set(pages.filter(page => page?.status === 'captured' && Array.isArray(page.evidence) && page.evidence.length > 0).map(page => page.id));
    add(capturedPages.size > 0, 'Apply requires at least one captured page with evidence from the target application.');
    choices.forEach(decision => add(['Approved', 'Deferred'].includes(decision?.status), `Apply blocked by unresolved decision: ${decision?.id ?? 'unknown'}.`));
    components.forEach(component => {
      add(text(component?.decisionId) && decisionIds.has(component.decisionId), `Apply requires a decision for component: ${component?.id ?? 'unknown'}.`);
      add(Array.isArray(component?.pageIds) && component.pageIds.some(id => capturedPages.has(id)), `Apply requires a captured page reference for component: ${component?.id ?? 'unknown'}.`);
      add(Array.isArray(component?.evidence) && component.evidence.length > 0, `Apply requires observed evidence for component: ${component?.id ?? 'unknown'}.`);
    });
    if (object(pack.tokens)) Object.entries(pack.tokens).forEach(([name, token]) => add(token?.status === 'Approved', `Apply requires an approved token: ${name}.`));
    for (const name of ['baseline-build', 'baseline-tests']) add(checks.some(check => check?.name === name && check.status === 'pass'), `Apply requires a passing ${name} check.`);
  }
  return errors;
}

export function parseArgs(argv, allowed) {
  const result = {};
  for (let i = 0; i < argv.length; i++) {
    const flag = argv[i];
    if (!allowed.includes(flag)) throw new Error(`Unknown argument: ${flag}`);
    if (flag === '--help' || flag === '--for-apply') { result[flag.slice(2)] = true; continue; }
    if (!argv[i + 1] || argv[i + 1].startsWith('--')) throw new Error(`Missing value for ${flag}`);
    result[flag.slice(2)] = argv[++i];
  }
  return result;
}
