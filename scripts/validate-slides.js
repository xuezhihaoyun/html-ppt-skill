#!/usr/bin/env node
/**
 * validate-slides.js — Validate slides.json against slot constraints in manifest.json
 *
 * Usage: node validate-slides.js <slides.json> [manifest.json]
 *
 * Exit code 0 = all slides pass. Exit code 1 = validation errors found.
 * This is Layer 2 of the three-layer quality gate:
 *   Layer 1: Rigid templates (agent can't modify CSS)
 *   Layer 2: This validator (catch over-length content before rendering)
 *   Layer 3: Puppeteer visual check (post-render overflow detection)
 */

const fs = require('fs');
const path = require('path');

// ── Paths ──
const slidesFile = process.argv[2];
const SKILL_DIR = path.resolve(__dirname, '..');
const manifestFile = process.argv[3] || path.join(SKILL_DIR, 'templates/slots/manifest.json');

if (!slidesFile) {
  console.error('Usage: node validate-slides.js <slides.json> [manifest.json]');
  process.exit(1);
}

const slides = JSON.parse(fs.readFileSync(slidesFile, 'utf-8'));
const manifest = JSON.parse(fs.readFileSync(manifestFile, 'utf-8'));
const rigidComponents = Object.keys(manifest.components);

let errors = [];
let warnings = [];

// ── Helpers ──
function validateText(val, slotDef, path) {
  if (val == null || val === '') {
    if (slotDef.required) errors.push(`  ERROR [${path}]: required but empty`);
    return;
  }
  const str = String(val);
  if (slotDef.maxLength && str.length > slotDef.maxLength) {
    errors.push(
      `  ERROR [${path}]: ${str.length}/${slotDef.maxLength} chars — "${str.substring(0, 30)}..."`
    );
  }
}

function validateArray(arr, arrayDef, basePath, itemSchema) {
  if (!Array.isArray(arr)) {
    errors.push(`  ERROR [${basePath}]: expected array`);
    return;
  }
  if (arrayDef.minItems && arr.length < arrayDef.minItems) {
    errors.push(`  ERROR [${basePath}]: need >= ${arrayDef.minItems} items, got ${arr.length}`);
  }
  if (arrayDef.maxItems && arr.length > arrayDef.maxItems) {
    errors.push(`  ERROR [${basePath}]: max ${arrayDef.maxItems} items, got ${arr.length} — SPLIT PAGE`);
  }
  arr.forEach((item, i) => {
    for (const [field, fieldDef] of Object.entries(itemSchema)) {
      validateText(item[field], fieldDef, `${basePath}[${i}].${field}`);
    }
  });
}

function validateObject(obj, objDef, basePath) {
  if (!obj || typeof obj !== 'object') {
    errors.push(`  ERROR [${basePath}]: expected object`);
    return;
  }
  for (const [field, fieldDef] of Object.entries(objDef.schema)) {
    if (fieldDef.type === 'array') {
      validateArray(obj[field], fieldDef, `${basePath}.${field}`, fieldDef.itemSchema);
    } else {
      validateText(obj[field], fieldDef, `${basePath}.${field}`);
    }
  }
}

// ── Global rules check ──
const GR = manifest.globalRules;

slides.forEach((slide, i) => {
  const num = i + 1;
  console.log(`\nSlide ${num}: ${slide.component || 'MANUAL'}`);

  // Component existence
  if (!slide.component) {
    console.log('  SKIP (no component — manual HTML slide)');
    return;
  }

  if (!rigidComponents.includes(slide.component)) {
    warnings.push(`  WARN: "${slide.component}" has no rigid template, use manual HTML`);
    return;
  }

  const comp = manifest.components[slide.component];

  // Title global check
  if (slide.data?.title && GR.stageTitleMaxLen && slide.data.title.length > GR.stageTitleMaxLen) {
    errors.push(
      `  ERROR [Slide ${num} title]: ${slide.data.title.length}/${GR.stageTitleMaxLen} chars`
    );
  }

  // Slot-level validation
  for (const [slotName, slotDef] of Object.entries(comp.slots)) {
    const val = slide.data?.[slotName];
    const slotPath = `Slide ${num} → ${slotName}`;

    if (slotDef.type === 'text') {
      validateText(val, slotDef, slotPath);
    } else if (slotDef.type === 'array') {
      validateArray(val, slotDef, slotPath, slotDef.itemSchema);
    } else if (slotDef.type === 'object') {
      validateObject(val, slotDef, slotPath);
    } else if (slotDef.type === 'number') {
      if (val != null) {
        if (slotDef.min != null && val < slotDef.min) errors.push(`  ERROR [${slotPath}]: min ${slotDef.min}`);
        if (slotDef.max != null && val > slotDef.max) errors.push(`  ERROR [${slotPath}]: max ${slotDef.max}`);
      }
    }
  }

  console.log(`  ${comp.name} — checked`);
});

// ── Results ──
console.log('\n═══════════════════════════════════════');
if (errors.length === 0 && warnings.length === 0) {
  console.log(`PASS — ${slides.length} slides validated, 0 errors, 0 warnings`);
  process.exit(0);
} else {
  if (errors.length > 0) {
    console.log(`ERRORS (${errors.length}):`);
    errors.forEach(e => console.log(e));
  }
  if (warnings.length > 0) {
    console.log(`WARNINGS (${warnings.length}):`);
    warnings.forEach(w => console.log(w));
  }
  if (errors.length > 0) process.exit(1);
  process.exit(0);
}
