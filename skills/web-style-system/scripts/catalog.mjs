const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const text = value => typeof value === 'string' && value.trim().length > 0;
const iso = value => text(value) && /^\d{4}-\d\d-\d\dT/.test(value) && !Number.isNaN(Date.parse(value));
const safePath = value => text(value) && !/[\u0000-\u001f]/.test(value)
  && !/^(?:[a-z][a-z\d+.-]*:|[\\/])/i.test(value)
  && !value.replaceAll('\\', '/').split('/').includes('..');

/** A coverage checklist, not a claim that every site uses every family. */
export function catalogCoverageTemplate() {
  return [
    ['branding', 'Brand identity and logo usage'], ['color', 'Semantic colors and contrast pairs'],
    ['typography', 'Titles, summaries, paragraphs, labels and metadata'], ['buttons', 'Primary, secondary, tertiary, destructive and disabled controls'],
    ['links', 'Inline, navigation and external links'], ['navigation', 'Header, footer, breadcrumbs, tabs and pagination'],
    ['layout', 'Page layouts, gutters, spacing and responsive behavior'], ['cards', 'Cards, panels, lists and tiles'],
    ['forms', 'Inputs, selects, textareas, labels and help'], ['selection', 'Checkboxes, radios and switches'],
    ['validation', 'Required, invalid, valid and error treatment'], ['tables', 'Data, summary and comparison tables'],
    ['charts', 'Chart types, legends, axes, labels and data states'], ['media', 'Images, cropping, aspect ratios and fallback treatment'],
    ['icons', 'Decorative icons, actionable icons and file icons'], ['status', 'Badges, counts, progress and status indicators'],
    ['dialogs', 'Dialogs, drawers, sheets and overlays'], ['menus', 'Menus, tooltips and popovers'],
    ['disclosures', 'Accordions and expandable sections'], ['feedback', 'Alerts, toasts and confirmation feedback'],
    ['loading', 'Loading, skeleton and pending states'], ['empty', 'Empty, unavailable and no-results states'],
    ['interaction', 'Hover, focus, pressed, selected and disabled states'],
  ].map(([id, label]) => ({ id, label, status: 'not-inspected', objectIds: [], reason: 'Not inspected in the current scope.' }));
}

export function createCatalog(scopeNote = 'Object coverage is not yet inspected; limit claims to recorded pages and states.') {
  return { version: '1.0', scopeNote, completeness: 'partial', coverage: catalogCoverageTemplate(), objects: [], findings: [] };
}

/** Validate recorded catalog structure and references; this does not prove observations or approval. */
export function validateCatalog(catalog, { pageIds = new Set(), decisionIds = new Set(), forApply = false } = {}) {
  const errors = [];
  const add = (condition, message) => { if (!condition) errors.push(message); };
  const pages = new Set(pageIds), decisions = new Set(decisionIds);
  if (!object(catalog)) return ['catalog must be an object.'];
  add(catalog.version === '1.0', 'catalog.version must be 1.0.');
  add(text(catalog.scopeNote), 'catalog.scopeNote must explain the inspected scope and limits.');
  add(['partial', 'scope-complete'].includes(catalog.completeness), 'catalog.completeness is invalid.');
  for (const key of ['coverage', 'objects', 'findings']) add(Array.isArray(catalog[key]), `catalog.${key} must be an array.`);
  const objects = Array.isArray(catalog.objects) ? catalog.objects : [];
  const coverage = Array.isArray(catalog.coverage) ? catalog.coverage : [];
  const findings = Array.isArray(catalog.findings) ? catalog.findings : [];
  function ids(items, label) {
    const seen = new Set();
    items.forEach((item, i) => {
      add(object(item), `${label}[${i}] must be an object.`);
      add(text(item?.id), `${label}[${i}].id is required.`);
      if (text(item?.id)) { add(!seen.has(item.id), `Duplicate ${label} id: ${item.id}.`); seen.add(item.id); }
    });
    return seen;
  }
  function styles(value, label) {
    add(object(value), `${label} must be a style object.`);
    if (!object(value)) return;
    add(Object.keys(value).every(text), `${label} needs non-empty property names.`);
    add(Object.values(value).every(v => typeof v === 'string' || (typeof v === 'number' && Number.isFinite(v))), `${label} values must be strings or finite numbers.`);
  }
  function evidence(items, label) {
    add(Array.isArray(items), `${label} must be an array.`);
    if (!Array.isArray(items)) return;
    items.forEach((entry, i) => {
      add(object(entry), `${label}[${i}] must be an object.`);
      if (entry?.pageId !== undefined) add(pages.has(entry.pageId), `${label}[${i}] references an unknown page.`);
      if (entry?.screenshot !== undefined) add(safePath(entry.screenshot), `${label}[${i}].screenshot must be a local relative path.`);
      add(text(entry?.note) || text(entry?.selector) || text(entry?.screenshot), `${label}[${i}] needs a note, selector, or screenshot.`);
    });
  }
  const objectIds = ids(objects, 'catalog.objects');
  const variantsByObject = new Map();
  ids(coverage, 'catalog.coverage');
  ids(findings, 'catalog.findings');
  objects.forEach((item, i) => {
    if (!object(item)) return;
    const label = `catalog.objects[${i}]`;
    for (const key of ['name', 'category', 'semanticRole']) add(text(item[key]), `${label}.${key} is required.`);
    add(object(item.usage) && text(item.usage.useWhen) && text(item.usage.avoidWhen), `${label}.usage needs useWhen and avoidWhen.`);
    add(Array.isArray(item.variants), `${label}.variants must be an array.`);
    const variants = Array.isArray(item.variants) ? item.variants : [];
    variantsByObject.set(item.id, ids(variants, `${label}.variants`));
    variants.forEach((variant, index) => {
      if (!object(variant)) return;
      const key = `${label}.variants[${index}]`;
      for (const field of ['label', 'selector', 'state']) add(text(variant[field]), `${key}.${field} is required.`);
      add(Array.isArray(variant.pageIds) && variant.pageIds.every(id => pages.has(id)), `${key}.pageIds references an unknown page or is not an array.`);
      add(['foreground-verified', 'sampled-unverified', 'source-only', 'synthetic'].includes(variant.visibility), `${key}.visibility is invalid.`);
      styles(variant.styles, `${key}.styles`);
      evidence(variant.evidence, `${key}.evidence`);
      if (variant.visibility === 'foreground-verified') {
        add(Array.isArray(variant.pageIds) && variant.pageIds.length > 0, `${key} needs a page for a foreground-verified observation.`);
        add(Array.isArray(variant.evidence) && variant.evidence.length > 0, `${key} needs evidence for a foreground-verified observation.`);
      }
      if (variant.viewport !== undefined) add(object(variant.viewport) && Number.isInteger(variant.viewport.width) && variant.viewport.width > 0 && Number.isInteger(variant.viewport.height) && variant.viewport.height > 0, `${key}.viewport is invalid.`);
    });
    add(object(item.standard), `${label}.standard must be an object.`);
    const standard = object(item.standard) ? item.standard : {};
    add(['Proposed', 'Approved', 'Not-defined'].includes(standard.status), `${label}.standard.status is invalid.`);
    styles(standard.styles, `${label}.standard.styles`);
    add(text(standard.useWhen) && text(standard.avoidWhen), `${label}.standard needs useWhen and avoidWhen.`);
    if (standard.stateStyles !== undefined) {
      add(object(standard.stateStyles), `${label}.standard.stateStyles must be an object.`);
      if (object(standard.stateStyles)) Object.entries(standard.stateStyles).forEach(([state, value]) => { add(text(state), `${label}.standard.stateStyles needs non-empty state names.`); styles(value, `${label}.standard.stateStyles.${state}`); });
    }
    if (standard.decisionId !== undefined) add(decisions.has(standard.decisionId), `${label}.standard.decisionId references an unknown decision.`);
    if (standard.status === 'Approved') add(text(standard.approvedBy) && iso(standard.approvedAt), `${label}.standard needs approvedBy and an ISO approvedAt for approval.`);
    add(object(item.consistency) && ['keep', 'normalize', 'exception', 'review', 'unverified'].includes(item.consistency.disposition) && text(item.consistency.rationale), `${label}.consistency needs a valid disposition and rationale.`);
    if (forApply) {
      add(standard.status === 'Approved', `Apply requires an approved catalog standard: ${item.id ?? 'unknown'}.`);
      add(text(standard.decisionId) && decisions.has(standard.decisionId), `Apply requires a decision for catalog object: ${item.id ?? 'unknown'}.`);
    }
  });
  coverage.forEach((entry, i) => {
    if (!object(entry)) return;
    const key = `catalog.coverage[${i}]`;
    add(text(entry.label), `${key}.label is required.`);
    add(['observed', 'not-observed', 'not-inspected', 'not-applicable'].includes(entry.status), `${key}.status is invalid.`);
    add(Array.isArray(entry.objectIds) && entry.objectIds.every(id => objectIds.has(id)), `${key}.objectIds references an unknown object or is not an array.`);
    if (entry.status !== 'observed') add(text(entry.reason), `${key} needs a reason for ${entry.status}.`);
    if (entry.status === 'observed') {
      add(Array.isArray(entry.objectIds) && entry.objectIds.length > 0, `${key} needs objectIds for observed coverage.`);
      if (Array.isArray(entry.objectIds)) entry.objectIds.forEach(id => {
        const item = objects.find(value => value?.id === id);
        add(Array.isArray(item?.variants) && item.variants.some(v => ['foreground-verified', 'sampled-unverified'].includes(v?.visibility)), `${key} needs a recorded observation for object: ${id}.`);
      });
    }
    if (catalog.completeness === 'scope-complete') add(entry.status !== 'not-inspected', `${key} cannot be not-inspected when catalog.completeness is scope-complete.`);
  });
  findings.forEach((finding, i) => {
    if (!object(finding)) return;
    const key = `catalog.findings[${i}]`;
    add(objectIds.has(finding.objectId), `${key}.objectId references an unknown object.`);
    for (const field of ['property', 'expected', 'recommendation']) add(text(finding[field]), `${key}.${field} is required.`);
    add(['difference', 'intentional-exception', 'suspected-defect', 'unverified'].includes(finding.classification), `${key}.classification is invalid.`);
    const variantIds = variantsByObject.get(finding.objectId) ?? new Set();
    add(Array.isArray(finding.variantIds) && finding.variantIds.every(id => variantIds.has(id)), `${key}.variantIds references an unknown variant for its object or is not an array.`);
    if (finding.decisionId !== undefined) add(decisions.has(finding.decisionId), `${key}.decisionId references an unknown decision.`);
  });
  return errors;
}
