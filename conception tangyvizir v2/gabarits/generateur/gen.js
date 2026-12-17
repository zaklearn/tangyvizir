// Générateur des gabarits TangyVizir v1.0 (EGRA / EGMA × AR / FR / EN)
// Usage : node gen.js <dossier_sortie>
const fs = require('fs');
const path = require('path');
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  AlignmentType, HeadingLevel, Header, Footer, PageNumber, LevelFormat, BorderStyle, HeightRule,
  VerticalAlign,
} = require('docx');
const I18N = require('./i18n');

const OUT = process.argv[2] || 'out';
const W = 9638;                       // largeur utile A4, marges 2 cm
const GREY = 'E7E6E6', HEAD = 'D0CECE', KEYC = '7F7F7F';
const TEMPLATE_VERSION = '1.0';

function build(test, lang) {
  const L = I18N[lang];
  const RTL = L.dir === 'rtl';

  // ── primitives ──────────────────────────────────────────────────────────
  const run = (text, o = {}) => new TextRun({
    text, bold: o.bold, boldComplexScript: o.bold, italics: o.italics, italicsComplexScript: o.italics,
    size: o.size || 20, sizeComplexScript: o.size || 20, color: o.color,
    font: o.mono ? 'Consolas' : 'Arial', rightToLeft: RTL && !o.mono,
  });
  const keyRun = (k) => run(`[${k}]`, { mono: true, size: 14, color: KEYC });
  const para = (children, o = {}) => new Paragraph({
    children: Array.isArray(children) ? children : [children],
    bidirectional: RTL, heading: o.heading, alignment: o.align,
    spacing: o.spacing || { before: 0, after: 60 }, keepNext: o.keepNext,
    pageBreakBefore: o.pageBreakBefore, numbering: o.numbering, run: o.run,
  });
  // paragraphe de clé machine : toujours LTR, aligné du côté de lecture
  const keyPara = (...keys) => new Paragraph({
    children: keys.flatMap((k, i) => (i ? [run('  ', { mono: true, size: 14 }), keyRun(k)] : [keyRun(k)])),
    bidirectional: false, alignment: RTL ? AlignmentType.RIGHT : AlignmentType.LEFT,
    spacing: { before: 0, after: 40 }, keepNext: true,
  });
  const text = (t, o = {}) => para(run(t, o), o);

  const border = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (children, w, o = {}) => new TableCell({
    children, width: { size: w, type: WidthType.DXA }, borders,
    shading: o.fill ? { type: ShadingType.CLEAR, color: 'auto', fill: o.fill } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 }, verticalAlign: o.valign || VerticalAlign.CENTER,
  });
  const labelCell = (label, key, w) => cell([para(run(label, { bold: true, size: 18 })), keyPara(key)], w, { fill: GREY });
  const valueCell = (val, w, big) => cell([para(run(val || '', { size: 20 }), { run: big ? { size: 28, sizeComplexScript: 28 } : undefined })], w);
  const table = (widths, rows) => new Table({
    width: { size: widths.reduce((a, b) => a + b, 0), type: WidthType.DXA },
    columnWidths: widths, rows, visuallyRightToLeft: RTL,
  });

  // tableau paramètres : libellé [clé] | valeur
  const paramTable = (rows) => table([3400, W - 3400], rows.map(([key, val, tall]) => new TableRow({
    height: tall ? { value: 1100, rule: HeightRule.ATLEAST } : undefined,
    children: [labelCell(L.f[key], key, 3400), valueCell(val, W - 3400)],
  })));

  // tableau liste : en-tête [clés de colonnes] + n lignes vides
  const listTable = (cols, widths, n, big) => {
    const header = new TableRow({
      tableHeader: true,
      children: cols.map((c, i) => cell([para(run(L.col[c.replace(/\d+$/, '')] + (/\d+$/.test(c) ? ' ' + c.match(/\d+$/)[0] : ''), { bold: true, size: 18 })), keyPara(c)], widths[i], { fill: HEAD })),
    });
    const body = Array.from({ length: n }, () => new TableRow({
      height: { value: 420, rule: HeightRule.ATLEAST },
      children: widths.map((w) => valueCell('', w, big)),
    }));
    return table(widths, [header, ...body]);
  };

  // grille d'éléments : r × c cellules vides
  const gridTable = (r, c) => {
    const w = Math.floor(W / c);
    return table(Array(c).fill(w), Array.from({ length: r }, () => new TableRow({
      height: { value: 470, rule: HeightRule.ATLEAST },
      children: Array.from({ length: c }, () => new TableCell({
        children: [para([], { align: AlignmentType.CENTER, run: { size: 28, sizeComplexScript: 28 } })],
        width: { size: w, type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
      })),
    })));
  };

  const caption = (label, key, hint) => [
    para([run(label, { bold: true, size: 20 }), run('  '), keyRun(key)], { spacing: { before: 200, after: 40 }, keepNext: true }),
    ...(hint ? [text(hint, { italics: true, size: 16, color: '595959', keepNext: true })] : []),
  ];
  const sectionHead = (label, key, o = {}) => [
    para(run(label, { bold: true, size: 30 }), { heading: HeadingLevel.HEADING_1, keepNext: true, pageBreakBefore: o.pageBreakBefore, spacing: { before: 240, after: 60 } }),
    keyPara(`section:${key}`),
  ];
  const FIRST = new Set(['T01', 'M01']);
  const taskHead = (id, type) => [
    para(run(`${id} · ${L.task[type]}`, { bold: true, size: 26 }), { heading: HeadingLevel.HEADING_2, keepNext: true, pageBreakBefore: !FIRST.has(id), spacing: { before: 120, after: 60 } }),
    keyPara(`task:${type}`, `id:${id}`),
  ];
  const spacer = () => para([], { spacing: { before: 0, after: 120 } });

  // ── blocs de tâches ─────────────────────────────────────────────────────
  const timedGrid = (id, type, rows, cols, autoStop) => [
    ...taskHead(id, type),
    paramTable([['include', L.yes], ['title', L.task[type]], ['duration_s', '60'], ['auto_stop', String(autoStop)], ['columns', String(cols)], ['assessor_instructions', '', true]]),
    ...caption(L.cap.practice, 'practice'),
    listTable(['item', 'expected'], [W / 2, W / 2], 2, true),
    ...caption(L.cap.items, 'items', L.hint.grid),
    gridTable(rows, cols),
    spacer(), paramTable([['end_message', '']]),
  ];
  const untimedList = (id, type, cols, widths, n, threshold, practiceCols, practiceWidths, hint) => [
    ...taskHead(id, type),
    paramTable([['include', L.yes], ['title', L.task[type]], ['incorrect_threshold', String(threshold)], ['assessor_instructions', '', true]]),
    ...(practiceCols ? [...caption(L.cap.practice, 'practice'), listTable(practiceCols, practiceWidths, 1, true)] : []),
    ...caption(L.cap.items, 'items', hint),
    listTable(cols, widths, n, true),
    spacer(), paramTable([['end_message', '']]),
  ];

  const EGRA = [
    // T01 compréhension orale
    [...taskHead('T01', 'listening_comprehension'),
      paramTable([['include', L.yes], ['title', L.task.listening_comprehension], ['assessor_instructions', '', true]]),
      ...caption(L.cap.passage_text, 'passage_text'),
      table([W], [new TableRow({ height: { value: 2200, rule: HeightRule.ATLEAST }, children: [valueCell('', W, true)] })]),
      ...caption(L.cap.questions, 'questions'),
      listTable(['code', 'question', 'expected'], [1300, 4669, 3669], 5),
      spacer(), paramTable([['end_message', '']])],
    // T02 conscience phonémique
    [...taskHead('T02', 'phonemic_awareness'),
      paramTable([['include', L.no], ['title', L.task.phonemic_awareness], ['subtype', L.hint.subtype], ['incorrect_threshold', '5'], ['assessor_instructions', '', true]]),
      ...caption(L.cap.practice, 'practice'),
      listTable(['ph_item', 'expected'], [W / 2, W / 2], 2, true),
      ...caption(L.cap.items, 'items'),
      listTable(['code', 'ph_item', 'expected'], [1300, 4169, 4169], 10, true),
      spacer(), paramTable([['end_message', '']])],
    timedGrid('T03', 'letter_sound', 10, 10, 10),
    timedGrid('T04', 'syllable_reading', 10, 10, 10),
    timedGrid('T05', 'familiar_word', 10, 5, 5),
    timedGrid('T06', 'nonword_reading', 10, 5, 5),
    // T07 lecture de texte + compréhension
    [...taskHead('T07', 'oral_reading_fluency'),
      paramTable([['include', L.yes], ['title', L.task.oral_reading_fluency], ['duration_s', '60'], ['auto_stop', ''], ['assessor_instructions', '', true]]),
      text(L.hint.orf_stop, { italics: true, size: 16, color: '595959' }),
      ...caption(L.cap.passage_lines, 'passage_lines'),
      listTable(['line', 'text'], [900, W - 900], 10, true),
      ...caption(L.cap.questions, 'questions'),
      listTable(['code', 'question', 'expected', 'min_line'], [1300, 4200, 2638, 1500], 6),
      spacer(), paramTable([['end_message', '']])],
  ];

  const EGMA = [
    timedGrid('M01', 'number_identification', 4, 5, 5),
    untimedList('M02', 'quantity_discrimination', ['code', 'number_a', 'number_b', 'correct'], [1300, 2779, 2779, 2780], 10, 4,
      ['number_a', 'number_b', 'correct'], [3212, 3212, 3214]),
    untimedList('M03', 'missing_number', ['code', 'term1', 'term2', 'term3', 'term4', 'correct'], [1300, 1667, 1667, 1667, 1667, 1670], 10, 4,
      ['term1', 'term2', 'term3', 'term4', 'correct'], [1927, 1927, 1927, 1927, 1930], L.hint.missing),
    // M04/M05 : opérations chronométrées (liste ordonnée = grille)
    ...['addition_l1', 'subtraction_l1'].map((type, i) => [
      ...taskHead(`M0${4 + i}`, type),
      paramTable([['include', L.yes], ['title', L.task[type]], ['duration_s', '60'], ['auto_stop', '5'], ['columns', '5'], ['assessor_instructions', '', true]]),
      ...caption(L.cap.practice, 'practice'),
      listTable(['operation', 'expected'], [W / 2, W / 2], 1, true),
      ...caption(L.cap.items, 'items', L.hint.timed_ops),
      listTable(['code', 'operation', 'expected'], [1300, 4169, 4169], 20, true),
      spacer(), paramTable([['end_message', '']]),
    ]),
    untimedList('M06', 'addition_l2', ['code', 'operation', 'expected'], [1300, 4169, 4169], 5, 4),
    untimedList('M07', 'subtraction_l2', ['code', 'operation', 'expected'], [1300, 4169, 4169], 5, 4),
    untimedList('M08', 'word_problems', ['code', 'problem', 'expected'], [1300, 5838, 2500], 6, 4),
  ];

  const qCols = ['code', 'question', 'type', 'answers', 'condition'];
  const qW = [1300, 3500, 1300, 2200, 1338];

  const children = [
    // couverture + guide
    para(run(L.title[test], { bold: true, size: 36 }), { align: AlignmentType.CENTER, spacing: { before: 600, after: 120 } }),
    para(run(L.subtitle, { size: 22, color: '404040' }), { align: AlignmentType.CENTER, spacing: { after: 120 } }),
    new Paragraph({ children: [keyRun(`template:TVZ-${test}-${TEMPLATE_VERSION}`), run('  ', { mono: true }), keyRun(`lang:${lang}`)], alignment: AlignmentType.CENTER, spacing: { after: 360 } }),
    para(run(L.guide_h, { bold: true, size: 26 }), { heading: HeadingLevel.HEADING_1, spacing: { before: 120, after: 120 } }),
    ...L.rules.map((r) => para(run(r, { size: 20 }), { numbering: { reference: 'rules', level: 0 }, spacing: { after: 80 } })),

    // 0. métadonnées
    ...sectionHead(L.sec.meta, 'meta', { pageBreakBefore: true }),
    paramTable([
      ['instrument_code', ''], ['instrument_title', ''], ['assessment', test], ['language', L.lang_value],
      ['grade', ''], ['country', ''], ['round', ''], ['version', '1.0'], ['author', ''], ['date', ''],
      ['code_correct', '1'], ['code_incorrect', '0'], ['code_no_response', '999'],
    ]),
    // 1. consentement
    ...sectionHead(L.sec.consent, 'consent'),
    paramTable([['consent_script', '', true], ['consent_question', ''], ['consent_code', 'consent'], ['consent_refusal', '']]),
    // 2. identification
    ...sectionHead(L.sec.ident, 'identification'),
    text(L.ident_note, { size: 18 }), text(L.types_legend, { italics: true, size: 16, color: '595959' }),
    ...caption(L.cap.ident, 'questions'),
    listTable(qCols, qW, 6),
    // 3. tâches
    ...sectionHead(L.sec.tasks, 'tasks', { pageBreakBefore: true }),
    ...(test === 'EGRA' ? EGRA : EGMA).flat(),
    // 4. questions complémentaires
    ...sectionHead(L.sec.context, 'context', { pageBreakBefore: true }),
    text(L.context_note, { size: 18 }), text(L.types_legend, { italics: true, size: 16, color: '595959' }),
    ...caption(L.cap.context, 'questions'),
    listTable(qCols, qW, 5),
    // 5. fin
    ...sectionHead(L.sec.end, 'end'),
    paramTable([['end_text', '', true]]),
  ];

  return new Document({
    title: L.title[test], subject: `TVZ-${test}-${TEMPLATE_VERSION}`, description: `TVZ-${test}-${TEMPLATE_VERSION}-${lang}`,
    creator: 'TangyVizir', keywords: `tangyvizir;template;${test};${lang}`,
    styles: {
      default: { document: { run: { font: 'Arial', size: 20 } } },
      paragraphStyles: [
        { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
          run: { font: 'Arial', size: 30, bold: true, color: '1F3864' }, paragraph: { spacing: { before: 240, after: 60 }, keepNext: true, outlineLevel: 0 } },
        { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
          run: { font: 'Arial', size: 26, bold: true, color: '2F5496' }, paragraph: { spacing: { before: 120, after: 60 }, keepNext: true, outlineLevel: 1 } },
      ],
    },
    numbering: { config: [{ reference: 'rules', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.', alignment: RTL ? AlignmentType.RIGHT : AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 500, hanging: 360 } } } }] }] },
    sections: [{
      properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
      headers: { default: new Header({ children: [para(run(L.header(test), { size: 14, color: KEYC }), { align: AlignmentType.CENTER })] }) },
      footers: { default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, bidirectional: RTL,
        children: [run(`${L.page} `, { size: 16, color: KEYC }), new TextRun({ children: [PageNumber.CURRENT], size: 16, color: KEYC })] })] }) },
      children,
    }],
  });
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  for (const test of ['EGRA', 'EGMA']) {
    for (const lang of ['ar', 'fr', 'en']) {
      const file = path.join(OUT, `TangyVizir_Gabarit_${test}_${lang.toUpperCase()}.docx`);
      fs.writeFileSync(file, await Packer.toBuffer(build(test, lang)));
      console.log('OK', file);
    }
  }
})().catch((e) => { console.error(e); process.exit(1); });
