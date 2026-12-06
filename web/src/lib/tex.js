import katex from 'katex';

const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

export function tex(s, display = false) {
  return katex.renderToString(s, { throwOnError: false, displayMode: display });
}

function inline(s) {
  // $...$ maths, **bold**, *italic*
  return s
    .split(/(\$[^$]+\$)/g)
    .map((part) =>
      part.startsWith('$') && part.endsWith('$') && part.length > 2
        ? tex(part.slice(1, -1))
        : esc(part)
            .replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>')
            .replace(/\*([^*]+)\*/g, '<i>$1</i>')
            .replace(/\n/g, '<br>')
    )
    .join('');
}

// A paragraph, or a bullet list when lines start with "- " or "* ".
function para(p) {
  const lines = p.split('\n');
  let html = '', buf = [], list = [];
  const flush = () => {
    if (buf.length) html += `<p>${inline(buf.join('\n'))}</p>`;
    if (list.length) html += `<ul>${list.map((l) => `<li>${inline(l)}</li>`).join('')}</ul>`;
    buf = []; list = [];
  };
  for (const l of lines) {
    const m = l.match(/^\s*[-*]\s+(.*)$/);
    if (m) { if (buf.length) { html += `<p>${inline(buf.join('\n'))}</p>`; buf = []; } list.push(m[1]); }
    else { if (list.length) flush(); buf.push(l); }
  }
  flush();
  return html;
}

// Small Markdown subset: paragraphs, $$display$$, $inline$, **bold**, *italic*.
export function md(src) {
  if (!src) return '';
  return src
    .split(/(\$\$[\s\S]+?\$\$)/g)
    .map((block) =>
      block.startsWith('$$')
        ? `<div class="disp">${tex(block.slice(2, -2), true)}</div>`
        : block
            .split(/\n\s*\n/)
            .filter((p) => p.trim())
            .map((p) => para(p.trim()))
            .join('')
    )
    .join('');
}
