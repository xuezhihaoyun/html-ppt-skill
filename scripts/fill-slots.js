#!/usr/bin/env node
/**
 * fill-slots.js — Generate slide HTML from slides.json + rigid templates
 *
 * Usage: node fill-slots.js <slides.json> <output-dir>
 *
 * This is the core of the rigid-template system:
 * - Agent outputs JSON data (slides.json), NOT HTML
 * - This script fills data into pre-built HTML templates
 * - Agent never touches CSS → layout stays stable
 *
 * For components with rigid templates (C2/C3/C4/T1-T3/FH/FV/BA/ST/QT/IL/KV/TI/IT/PG):
 *   → HTML is generated entirely by this script
 *
 * For slides without a rigid template (cover, transition, ending, or custom):
 *   → slide.html field is used directly (backward-compatible)
 */

const fs = require('fs');
const path = require('path');

// ── Paths ──
const SKILL_DIR = path.resolve(__dirname, '..');
const SLOTS_DIR = path.join(SKILL_DIR, 'templates/slots');
const SKELETON_FILE = path.join(SKILL_DIR, 'templates/page_skeleton.html');
const NAV_FILE = path.join(SKILL_DIR, 'templates/navigation.js');

// ── Component HTML generators ──
// Each function produces the inner HTML for .slide, with all CSS classes
// locked to the values defined in component_catalog.md / page_skeleton.html.

const generators = {

  C3(data) {
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="cards-grid c3">
${data.cards.map(c => `        <div class="card">
          <div class="card-title">${esc(c.heading)}</div>
          <div class="card-text">${esc(c.desc)}</div>
        </div>`).join('\n')}
      </div>
    </div>`;
  },

  C2(data) {
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="cards-grid c2">
${data.cards.map(c => `        <div class="card">
          <div class="card-title">${esc(c.heading)}</div>
          <div class="card-text">${esc(c.desc)}</div>
        </div>`).join('\n')}
      </div>
    </div>`;
  },

  C4(data) {
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="cards-grid c4">
${data.cards.map(c => `        <div class="card">
          <div class="card-title">${esc(c.heading)}</div>
          <div class="card-text">${esc(c.desc)}</div>
        </div>`).join('\n')}
      </div>
    </div>`;
  },

  T1(data) { return generateTable(data, 't1'); },
  T2(data) { return generateTable(data, 't2'); },
  T3(data) { return generateTable(data, 't3'); },

  FH(data) {
    const steps = data.steps.map((s, i) => {
      const circle = `<div class="flow-circle">${i + 1}</div>`;
      const label = `<div class="flow-label">${esc(s.label)}</div>`;
      const desc = s.desc ? `<div class="flow-desc">${esc(s.desc)}</div>` : '';
      return `        <div class="flow-step">${circle}${label}${desc}</div>`;
    });
    const arrows = [];
    steps.forEach((step, i) => {
      arrows.push(step);
      if (i < steps.length - 1) {
        arrows.push(`        <div class="flow-arrow">&rarr;</div>`);
      }
    });
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="flow-h">
${arrows.join('\n')}
      </div>
    </div>`;
  },

  FV(data) {
    const items = data.items.map(item =>
      `        <div class="tl-item">
          <div class="tl-dot"></div>
          <div class="tl-year">${esc(item.year)}</div>
          <div class="tl-content">
            <div class="tl-title">${esc(item.heading)}</div>
            ${item.desc ? `<div class="tl-desc">${esc(item.desc)}</div>` : ''}
          </div>
        </div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="timeline">
${items}
      </div>
    </div>`;
  },

  BA(data) {
    const leftItems = data.left.items.map(item =>
      `          <div class="compare-item">${esc(item.text)}</div>`
    ).join('\n');
    const rightItems = data.right.items.map(item =>
      `          <div class="compare-item">${esc(item.text)}</div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="compare">
        <div class="compare-side compare-left">
          <div class="compare-label">${esc(data.left.label)}</div>
${leftItems}
        </div>
        <div class="compare-side compare-right">
          <div class="compare-label">${esc(data.right.label)}</div>
${rightItems}
        </div>
      </div>
    </div>`;
  },

  ST(data) {
    const colClass = data.stats.length <= 3 ? 's3' : 's4';
    const stats = data.stats.map(s =>
      `        <div class="stat-box">
          <div>
            <span class="stat-number">${esc(s.number)}</span>
            ${s.unit ? `<span class="stat-unit">${esc(s.unit)}</span>` : ''}
          </div>
          <div class="stat-label">${esc(s.label)}</div>
        </div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="stats-grid ${colClass}">
${stats}
      </div>
    </div>`;
  },

  QT(data) {
    const title = data.title ? `    <div class="stage-title">${esc(data.title)}</div>\n` : '';
    return `${title}    <div class="stage-body">
      <div class="quote-box">
        <div class="quote-text">${esc(data.text)}</div>
        ${data.source ? `<div class="quote-source">—— ${esc(data.source)}</div>` : ''}
      </div>
    </div>`;
  },

  IL(data) {
    const items = data.items.map(item =>
      `        <div class="icon-item">
          <div class="icon-badge">${esc(item.icon)}</div>
          <div class="icon-item-text">${esc(item.text)}</div>
        </div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="icon-list">
${items}
      </div>
    </div>`;
  },

  KV(data) {
    const pairs = data.pairs.map(p =>
      `        <div class="kv-item">
          <span class="kv-key">${esc(p.key)}</span>
          <span class="kv-value">${esc(p.value)}</span>
        </div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="kv-list">
${pairs}
      </div>
    </div>`;
  },

  TI(data) {
    const title = data.title ? `    <div class="stage-title">${esc(data.title)}</div>\n` : '';
    return `${title}    <div class="stage-body">
      <div class="split-layout ti">
        <div class="split-text">
          <h3>${esc(data.heading)}</h3>
          <p>${esc(data.paragraph)}</p>
        </div>
        <div class="split-image">
          <img src="${esc(data.imageSrc)}" alt="" style="width:100%;height:100%;object-fit:cover;border-radius:10px">
        </div>
      </div>
    </div>`;
  },

  IT(data) {
    const title = data.title ? `    <div class="stage-title">${esc(data.title)}</div>\n` : '';
    return `${title}    <div class="stage-body">
      <div class="split-layout it">
        <div class="split-image">
          <img src="${esc(data.imageSrc)}" alt="" style="width:100%;height:100%;object-fit:cover;border-radius:10px">
        </div>
        <div class="split-text">
          <h3>${esc(data.heading)}</h3>
          <p>${esc(data.paragraph)}</p>
        </div>
      </div>
    </div>`;
  },

  PG(data) {
    const phases = data.phases.map(p =>
      `        <div class="phase-row">
          <span class="phase-label">${esc(p.label)}</span>
          <div style="flex:1;background:var(--border);border-radius:6px;overflow:hidden">
            <div class="phase-bar" style="width:${p.percent}%"></div>
          </div>
          <span class="phase-value">${esc(p.display || p.percent + '%')}</span>
        </div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="phases">
${phases}
      </div>
    </div>`;
  },

  // ── 法律可视化三件套（2026-11-04 补，原只有 CSS 没有生成器）──

  EC(data) {
    const evidence = data.evidence.map(e =>
      `        <div class="evidence-item"><strong>${esc(e.label)}</strong><span>${esc(e.desc)}</span></div>`
    ).join('\n');
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="evidence-chain">
        <div class="evidence-stack">
${evidence}
        </div>
        <div class="chain-arrow">&rarr;</div>
        <div class="fact-node"><strong>${esc(data.fact.label)}</strong><span>${esc(data.fact.desc)}</span></div>
        <div class="chain-arrow">&rarr;</div>
        <div class="result-node"><strong>${esc(data.conclusion.label)}</strong><span>${esc(data.conclusion.desc)}</span></div>
      </div>
    </div>`;
  },

  DF(data) {
    const boxW = 200, boxH = 82;
    const pts = {};
    const nodes = data.nodes.map(n => {
      pts[n.id] = { x: n.x, y: n.y };
      const kind = n.kind ? ` ${n.kind}` : '';
      return `        <div class="decision-node${kind}" style="left:${n.x}px;top:${n.y}px">${esc(n.text)}</div>`;
    }).join('\n');
    const lineStyle = {
      risk: { color: '#C84C4C', dash: ' stroke-dasharray="12 9"', marker: 'dfR' },
      result: { color: '#4E8B72', dash: '', marker: 'dfG' },
      default: { color: '#1a2a4a', dash: '', marker: 'dfA' },
    };
    const lines = data.edges.filter(e => pts[e.from] && pts[e.to]).map(e => {
      const a = pts[e.from], b = pts[e.to];
      const s = lineStyle[e.kind] || lineStyle.default;
      const x1 = a.x + boxW / 2, y1 = a.y + boxH / 2, x2 = b.x + boxW / 2, y2 = b.y + boxH / 2;
      return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${s.color}" stroke-width="3"${s.dash} marker-end="url(#${s.marker})"/>`;
    }).join('');
    const tags = data.edges.filter(e => e.label && pts[e.from] && pts[e.to]).map(e => {
      const a = pts[e.from], b = pts[e.to];
      const mx = (a.x + b.x) / 2 + boxW / 2, my = (a.y + b.y) / 2 + boxH / 2;
      return `        <span class="decision-tag" style="left:${Math.round(mx - 18)}px;top:${Math.round(my - 14)}px">${esc(e.label)}</span>`;
    }).join('\n');
    const defs = `<defs>${['dfA:#1a2a4a', 'dfG:#4E8B72', 'dfR:#C84C4C'].map(d => {
      const [id, color] = d.split(':');
      return `<marker id="${id}" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="${color}"/></marker>`;
    }).join('')}</defs>`;
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="decision-flow">
        <svg viewBox="0 0 1480 480" preserveAspectRatio="none">${defs}${lines}</svg>
${nodes}
${tags}
      </div>
    </div>`;
  },

  LR(data) {
    const boxW = 190, boxH = 92;
    const pts = {};
    const ents = data.entities.map(n => {
      pts[n.id] = { x: n.x, y: n.y };
      const kind = n.kind ? ` ${n.kind}` : '';
      return `        <div class="legal-entity${kind}" style="left:${n.x}px;top:${n.y}px"><strong>${esc(n.label)}</strong><span>${esc(n.meta || '')}</span></div>`;
    }).join('\n');
    const lineStyle = {
      contract: { color: '#1a2a4a', width: 4, dash: '', marker: 'lrA' },
      money: { color: '#c9a227', width: 5, dash: '', marker: 'lrG' },
      dispute: { color: '#C84C4C', width: 4, dash: ' stroke-dasharray="12 9"', marker: 'lrR' },
    };
    const lines = data.edges.filter(e => pts[e.from] && pts[e.to]).map(e => {
      const a = pts[e.from], b = pts[e.to];
      const s = lineStyle[e.kind] || lineStyle.contract;
      const x1 = a.x + boxW / 2, y1 = a.y + boxH / 2, x2 = b.x + boxW / 2, y2 = b.y + boxH / 2;
      return `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${s.color}" stroke-width="${s.width}"${s.dash} marker-end="url(#${s.marker})"/>`;
    }).join('');
    const labels = data.edges.filter(e => e.label && pts[e.from] && pts[e.to]).map(e => {
      const a = pts[e.from], b = pts[e.to];
      const mx = (a.x + b.x) / 2 + boxW / 2, my = (a.y + b.y) / 2 + boxH / 2;
      return `        <span class="legal-line-label" style="left:${Math.round(mx - 26)}px;top:${Math.round(my - 14)}px">${esc(e.label)}</span>`;
    }).join('\n');
    const defs = `<defs>${['lrA:#1a2a4a', 'lrG:#c9a227', 'lrR:#C84C4C'].map(d => {
      const [id, color] = d.split(':');
      return `<marker id="${id}" markerWidth="10" markerHeight="10" refX="8" refY="3" orient="auto"><path d="M0,0 L0,6 L9,3 z" fill="${color}"/></marker>`;
    }).join('')}</defs>`;
    const legend = data.legend ? `        <div class="legal-legend">${data.legend.map(l => `<span><i style="background:${l.color}"></i>${esc(l.text)}</span>`).join('')}</div>\n` : '';
    return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <div class="legal-map">
        <svg viewBox="0 0 1480 480" preserveAspectRatio="none">${defs}${lines}</svg>
${ents}
${labels}
${legend}      </div>
    </div>`;
  }
};

// ── Helpers ──

function esc(str) {
  if (str == null) return '';
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function generateTable(data, cssClass) {
  const ths = data.headers.map(h => `            <th>${esc(h.text)}</th>`).join('\n');
  const rows = data.rows.map(row => {
    const tds = row.cells.map(c => `              <td>${esc(c.text)}</td>`).join('\n');
    return `          <tr>\n${tds}\n            </tr>`;
  }).join('\n');
  return `    <div class="stage-title">${esc(data.title)}</div>
    <div class="stage-body">
      <table class="${cssClass}">
        <thead>
          <tr>
${ths}
          </tr>
        </thead>
        <tbody>
${rows}
        </tbody>
      </table>
    </div>`;
}

/**
 * Extract CSS from the <style> block in page_skeleton.html
 */
function extractCSS(skeletonHTML) {
  const match = skeletonHTML.match(/<style>([\s\S]*?)<\/style>/);
  return match ? match[1] : '';
}

/**
 * Assemble a complete standalone HTML page for one slide.
 * CSS is inlined (no external dependency), navigation.js is embedded.
 */
function assemblePage(slideHTML, css, navJS, slideNum, totalSlides, slideTitle) {
  return `<!DOCTYPE html>
<html lang="zh">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>${esc(slideTitle || 'Slide ' + slideNum)}</title>
  <style>${css}
  </style>
</head>
<body>
  <div id="progress"></div>

  <div class="slide" id="s0">
${slideHTML}
  </div>

  <div id="nav">
    <button onclick="prev()" title="上一张">&#8249;</button>
    <span id="counter">${slideNum} / ${totalSlides}</span>
    <button onclick="next()" title="下一张">&#8250;</button>
  </div>

  <script>
${navJS}
  </script>
</body>
</html>`;
}

// ── Main ──

function fill(slidesFile, outputDir) {
  const slides = JSON.parse(fs.readFileSync(slidesFile, 'utf-8'));
  const skeletonHTML = fs.readFileSync(SKELETON_FILE, 'utf-8');
  const css = extractCSS(skeletonHTML);
  const navJS = fs.readFileSync(NAV_FILE, 'utf-8');
  const totalSlides = slides.length;

  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  let rigidCount = 0;
  let manualCount = 0;

  slides.forEach((slide, i) => {
    const slideNum = i + 1;
    const padded = String(slideNum).padStart(2, '0');
    let slideHTML;

    if (slide.component && generators[slide.component]) {
      slideHTML = generators[slide.component](slide.data);
      rigidCount++;
      console.log(`  slide_${padded}.html — ${slide.component} (rigid template)`);
    } else if (slide.html) {
      slideHTML = slide.html;
      manualCount++;
      console.log(`  slide_${padded}.html — manual HTML`);
    } else {
      console.error(`  ERROR: slide ${slideNum} has no component and no html field`);
      process.exit(1);
    }

    const fullHTML = assemblePage(
      slideHTML, css, navJS, slideNum, totalSlides,
      slide.data?.title || slide.title || `Slide ${slideNum}`
    );
    fs.writeFileSync(path.join(outputDir, `slide_${padded}.html`), fullHTML);
  });

  console.log(`\nGenerated ${totalSlides} slides:`);
  console.log(`  ${rigidCount} via rigid templates (CSS locked)`);
  console.log(`  ${manualCount} via manual HTML (agent-written)`);
  console.log(`\nOutput: ${outputDir}/`);
  console.log(`Next: python3 ${path.join(SKILL_DIR, 'templates/merge_slides.py')}`);
}

// ── Entry ──
const slidesFile = process.argv[2];
const outputDir = process.argv[3] || './output';

if (!slidesFile) {
  console.error('Usage: node fill-slots.js <slides.json> <output-dir>');
  process.exit(1);
}

try {
  fill(slidesFile, outputDir);
} catch (err) {
  console.error('Error:', err.message);
  process.exit(1);
}
