import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import { PageHeader, Shell } from '../../../components/archive';
import { label, money } from '../../../lib/financial-types';
import { DemoFindings } from '../findings-table';
import { modules } from '../labels';
import snapshot from '../snapshot.json';

export const metadata: Metadata = { title: 'Live Demo | Invisible Revenue' };
export const dynamic = 'force-static';
export const dynamicParams = false;

const sections = [
  { slug: '', label: 'Executive overview' },
  { slug: 'findings', label: 'Findings register' },
  { slug: 'reports', label: 'Reports' },
] as const;

export function generateStaticParams() {
  return [
    { screen: [] }, { screen: ['findings'] }, { screen: ['reports'] },
    ...snapshot.cases.map((item) => ({ screen: ['findings', item.id] })),
  ];
}

type Case = typeof snapshot.cases[number];
const totals = [
  ['Suspected revenue exposure', snapshot.summary.suspected_revenue_exposure],
  ['Outstanding receivables', snapshot.summary.outstanding_receivables],
  ['Unallocated cash', snapshot.summary.variances_by_classification.unallocated_cash],
  ['Verified recovered revenue', snapshot.summary.verified_recovered_revenue],
];

function FinancialPosition() {
  return <section aria-labelledby="position" className="fin-executive">
    <div><h2 id="position">Financial position</h2>
      <p className="fin-context">Reporting date <time>{snapshot.reporting_date}</time></p>
      <p className="fin-help">{snapshot.summary.finding_count} open investigations</p>
    </div>
    <dl className="fin-metrics">{totals.map(([name, value]) =>
      <div key={name}><dt>{name}</dt><dd className="fin-money">{money(value)}</dd></div>)}</dl>
  </section>;
}

function Dossier({ item }: { item: Case }) {
  return <>
    <div className="fin-dossier-heading"><div>
      <p className="ds-reference">{item.subject_reference} · {item.rule_code}</p>
      <h2>{modules[item.module] ?? label(item.rule_code)}</h2>
      <p>{item.explanation}</p>
    </div></div>
    <div className="fin-dossier">
      <nav className="fin-evidence-index" aria-label="Evidence index">
        <h3>Source evidence</h3>
        {item.documents.map((doc, index) => <div key={`${doc.file}:${doc.row}`}>
          <a href={`#document-${index + 1}`}>{label(doc.table)}</a>
          <span className="ds-reference">{doc.fields.reference}</span>
        </div>)}
      </nav>
      <section aria-label="Source documents">
        {item.documents.map((doc, index) =>
          <article className="fin-document" id={`document-${index + 1}`} key={`${doc.file}:${doc.row}`}>
            <h3>{label(doc.table)}</h3>
            <p className="fin-context">{doc.file} · Row {doc.row}</p>
            <dl>{Object.entries(doc.fields).map(([field, value]) =>
              <div key={field}><dt>{label(field)}</dt><dd>{value}</dd></div>)}</dl>
            <details><summary>Source fingerprint</summary><code className="fin-break">{doc.sha256}</code></details>
          </article>)}
      </section>
      <aside className="fin-case-review" aria-label="Investigation assessment">
        <h3>Assessment</h3>
        <p>{label(item.classification)} · {label(item.priority)} priority</p>
        <dl className="fin-facts">
          <div><dt>Expected</dt><dd>{money(item.expected_amount)}</dd></div>
          <div><dt>Recorded</dt><dd>{money(item.actual_amount)}</dd></div>
          <div><dt>Variance</dt><dd>{money(item.discrepancy)}</dd></div>
        </dl>
        <h3>Recommended review</h3><p>{item.recommended_action}</p>
      </aside>
    </div>
  </>;
}

function Report() {
  return <>
    <FinancialPosition />
    <section><h2>Findings by rule family</h2>
      <ul className="fin-record-list">{Object.entries(snapshot.summary.findings_by_module).map(([module, count]) =>
        <li key={module}><span>{modules[module] ?? module}</span><strong>{count}</strong></li>)}</ul>
    </section>
    <section><h2>Report basis</h2>
      <p>Rule set {snapshot.rule_version} evaluated the synthetic records through {snapshot.reporting_date}.
        Unallocated cash and outstanding receivables are reported separately from suspected exposure.</p>
      <details><summary>Snapshot fingerprint</summary><code className="fin-break">{snapshot.source_sha256}</code></details>
    </section>
  </>;
}

export default async function PublicDemo({ params }: { params: Promise<{ screen?: string[] }> }) {
  const { screen = [] } = await params;
  const [slug = '', id] = screen;
  const section = sections.find((item) => item.slug === slug);
  const dossier = slug === 'findings' && id ? snapshot.cases.find((item) => item.id === id) : undefined;
  if (!section || screen.length > 2 || (id && !dossier)) notFound();
  const navigation = sections.map((item) => ({
    href: item.slug ? `/demo/${item.slug}` : '/demo',
    label: item.label, current: slug === item.slug,
  }));
  return <Shell sections={navigation} note="Synthetic demonstration">
    <PageHeader title={dossier ? 'Revenue Evidence Dossier' : section.label}
      subtitle="Public demonstration · Read-only synthetic data" />
    {dossier ? <Dossier item={dossier} /> : slug === 'reports' ? <Report /> :
      slug === 'findings' ? <DemoFindings cases={snapshot.cases} filter /> :
        <><FinancialPosition />
          <section><h2>Investigations</h2><DemoFindings cases={snapshot.cases} /></section></>}
  </Shell>;
}
