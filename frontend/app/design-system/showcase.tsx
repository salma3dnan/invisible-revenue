'use client';

import { useState } from 'react';
import {
  Button, classifications, Evidence, Field, FindingCard, FindingTable,
  Metric, PageHeader, Panel, Shell, State, type Classification, type Finding,
} from '../../components/archive';

const findings: Finding[] = [
  { reference: 'DEMO-014', title: 'Completed service without invoice', source: 'Service completion · DEMO-SV-14',
    category: 'exposure', minorUnits: 2468000, severity: 'High', status: 'Open' },
  { reference: 'DEMO-019', title: 'Receipt awaiting allocation', source: 'Receipt register · DEMO-RC-19',
    category: 'cash', minorUnits: 825000, severity: 'Medium', status: 'In review' },
  { reference: 'DEMO-023', title: 'Invoice balance outstanding', source: 'Invoice register · DEMO-IV-23',
    category: 'receivable', minorUnits: 648050, severity: 'Medium', status: 'Open' },
  { reference: 'DEMO-028', title: 'Recovery confirmed against receipt', source: 'Recovery record · DEMO-RV-28',
    category: 'recovered', minorUnits: 195000, severity: 'Low', status: 'Verified' },
  { reference: 'DEMO-031', title: 'Allocation reference mismatch', source: 'Allocation register · DEMO-AL-31',
    category: 'control', minorUnits: 110000, severity: 'Low', status: 'Open' },
];
const palette = [
  ['Ivory', '#F5F1E8'], ['Beige', '#E3DACB'], ['Deep ink', '#252421'],
  ['Burgundy', '#702F38'], ['Olive', '#515A40'], ['Stone', '#6D675F'],
];

export default function Showcase() {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('');
  const [descending, setDescending] = useState(true);
  const [selected, setSelected] = useState<Finding | null>(null);
  const [dialog, setDialog] = useState(false);
  const [reference, setReference] = useState('');
  const [validated, setValidated] = useState(false);
  const rows = findings.filter((item) =>
    (!category || category === item.category) &&
    `${item.title} ${item.reference}`.toLowerCase().includes(query.trim().toLowerCase())
  ).sort((a, b) => descending ? b.minorUnits - a.minorUnits : a.minorUnits - b.minorUnits);
  function clearFilters() { setQuery(''); setCategory(''); }

  return <Shell note="Internal design reference" sections={[
    { href: '#overview', label: 'Overview' },
    { href: '#register', label: 'Findings register' },
    { href: '#components', label: 'Components' },
  ]}>
    <PageHeader title="Design system" subtitle="Financial Intelligence Archive" note="Synthetic demonstration data" />
    <section aria-labelledby="financial-heading">
      <h2 id="financial-heading">Financial presentation</h2>
      <dl className="ds-metrics">{(Object.keys(classifications) as Classification[]).map((key) =>
        <Metric key={key} category={key} minorUnits={findings.find((item) => item.category === key)!.minorUnits} />
      )}</dl>
    </section>
    <section id="register" aria-labelledby="register-heading">
      <div className="ds-section-heading">
        <h2 id="register-heading">Findings register</h2>
        <details className="ds-actions"><summary className="ds-button">Actions</summary>
          <div><Button onClick={(event) => {
            const details = event.currentTarget.closest('details');
            details?.removeAttribute('open');
            details?.querySelector('summary')?.focus();
            setDialog(true);
          }}>About this register</Button></div>
        </details>
      </div>
      <div className="ds-filters">
        <Field label="Search findings">{(field) => <input {...field} type="search"
          placeholder="Title or reference" value={query} onChange={(event) => setQuery(event.target.value)} />}</Field>
        <Field label="Classification">{(field) => <select {...field} value={category}
          onChange={(event) => setCategory(event.target.value)}>
          <option value="">All classifications</option>
          {Object.entries(classifications).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select>}</Field>
        <Button onClick={clearFilters}>Clear filters</Button>
      </div>
      <p className="ds-count" aria-live="polite">{rows.length} {rows.length === 1 ? 'finding' : 'findings'}</p>
      {rows.length ? <FindingTable rows={rows} onOpen={setSelected} descending={descending}
        onSort={() => setDescending(!descending)} /> :
        <State kind="empty"><strong>No matching findings</strong><p>Change the search or classification.</p></State>}
    </section>
    <section id="components" aria-labelledby="components-heading">
      <h2 id="components-heading">Component reference</h2>
      <ul className="ds-palette" aria-label="Archive palette">{palette.map(([label, color]) =>
        <li key={label}><span style={{ backgroundColor: color }} /><strong>{label}</strong><code>{color}</code></li>
      )}</ul>
      <div className="ds-detail-grid">
        <FindingCard finding={findings[0]} onOpen={() => setSelected(findings[0])} />
        <form className="ds-validation-example" onSubmit={(event) => { event.preventDefault(); setValidated(true); }}>
          <h3>Validation example</h3>
          <Field label="Evidence reference" error={validated && !reference.trim() ? 'Enter an evidence reference.' : undefined}>
            {(field) => <input {...field} value={reference} onChange={(event) => { setReference(event.target.value); setValidated(false); }} />}
          </Field>
          <Button type="submit" variant="primary">Validate reference</Button>
          {validated && reference.trim() && <p role="status">Reference entered.</p>}
        </form>
      </div>
      <div className="ds-detail-grid">
        <State kind="loading">Loading evidence…</State>
        <State kind="error"><strong>Evidence unavailable</strong><p>The source could not be opened.</p></State>
      </div>
    </section>
    <Panel open={!!selected} onClose={() => setSelected(null)} title="Evidence preview" drawer>
      {selected && <Evidence finding={selected} />}
    </Panel>
    <Panel open={dialog} onClose={() => setDialog(false)} title="About this register">
      <p>The register uses fictional findings to demonstrate filtering, sorting and evidence presentation.</p>
    </Panel>
    <footer className="ds-footer">Invisible Revenue · Design system</footer>
  </Shell>;
}
