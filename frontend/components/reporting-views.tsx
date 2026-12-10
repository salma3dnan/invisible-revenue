import { State } from './archive';
import { Choice, SubmitForm } from './financial-forms';
import { href, type ViewProps } from './financial-views';
import { financial } from '../lib/financial';
import { label, money, timestamp, type Activity, type Page, type Run } from '../lib/financial-types';

type IndexItem = { id: string; scope: string; basis: string; created_at: string };
type SavedRun = Run & { summary: Record<string, unknown> };
type SavedReport = IndexItem & Page<Record<string, unknown>> & {
  cutoff: string; run: SavedRun | null; comparison: SavedRun | null; counts: Record<string, number>;
  totals: Record<string, string | number | null>;
  recovery_exceptions?: {id:number; allocation_ref:string; reason?:string; warning?:string}[];
  groups: Record<string, Record<string, number>>;
  department_exposure: Record<string, string>;
  investigation_aging?: Record<string, number>;
  import_quality: { latest_accepted_at: string | null; outcomes: Record<string, number> };
};

const monetary = new Set(['suspected_exposure', 'confirmed_exposure', 'verified_recovery', 'remaining_recoverable',
  'outstanding_receivables', 'unallocated_cash', 'verified_gross', 'recovery_adjustments']);
const kinds = { executive: 'Executive report', findings: 'Investigation findings', recovery: 'Verified recovery', dossier: 'Evidence dossier' };
const scalar = (v: unknown) => v == null ? '—' : typeof v === 'object' ? JSON.stringify(v) : String(v);
const columns: Record<string, string[]> = {
  findings: ['subject_reference', 'classification', 'priority', 'status', 'age_days', 'report_exposure'],
  settlements: ['allocation_ref', 'settled_on', 'amount', 'net_amount'],
  confirmations: ['finding_id', 'confirmed_at', 'confirmed_amount'],
  audit: ['occurred_at', 'email', 'action', 'detail'],
};

function Pagination({ url, offset, next, section }: { url: string; offset: string; next: number | null; section?: string }) {
  if (Number(offset) === 0 && next === null) return null;
  return <nav aria-label="Pagination" className="fin-pagination">
    {Number(offset) > 0 && <a href={href(url,{section,offset:Math.max(0, Number(offset) - 25)})}>Previous</a>}
    {next !== null && <a href={href(url,{section,offset:next})}>Next</a>}
  </nav>;
}

export async function Reporting({ org, owner, query, reportId }: ViewProps & { reportId?: string }) {
  const root = `/workspace/${org}/reports`;
  const endpoint = `/api/financial/${org}/reports`;
  const offset = typeof query.offset === 'string' && /^\d+$/.test(query.offset) ? query.offset : '0';
  if (!reportId) {
    const finding = typeof query.finding === 'string' && /^[0-9a-f]{64}$/.test(query.finding) ? query.finding : undefined;
    const selected = typeof query.run === 'string' && /^[0-9a-f]{64}$/.test(query.run) ? query.run : undefined;
    const [saved, runs] = await Promise.all([
      financial<Page<IndexItem>>(org, href('reports', {offset})), financial<Page<Run>>(org, 'runs?limit=100'),
    ]);
    const runOptions = runs.items.map(run => ({value:run.run_id, text:`${run.reporting_date} · ${run.run_id.slice(0,10)}`}));
    return <><section><h2>{finding ? 'Save a dossier report' : 'Save a financial report'}</h2>
      {owner ? <SubmitForm endpoint={endpoint} resultPath={`${root}/`} action="Save report">
        {finding && <input type="hidden" name="finding_id" value={finding} />}
        {finding && selected ? <><input type="hidden" name="run_id" value={selected} />
          <Choice title="Decision cutoff" name="basis" options={[{value:'current',text:'Current investigation decisions'},
            {value:'historical',text:'At detection completion'}]} /></> :
          <Choice title="Reporting snapshot" name="run_id" required={false} defaultValue={selected}
            options={[{value:'',text:'Latest run and current decisions'}, ...runOptions]} />}
        {!finding && <Choice title="Compare with a detection run" name="comparison_id" required={false}
          options={[{value:'',text:'No comparison'}, ...runOptions]} />}
        <p className="fin-help">Historical reports use decisions recorded by the run’s completion. Saved reports preserve their totals and evidence.</p>
      </SubmitForm> : <p>Organization owners can save reports. Members can review and download saved reports.</p>}
    </section>
    <section><h2>Saved reports</h2>{saved.items.length ? <ul className="fin-record-list">{saved.items.map(item =>
      <li key={item.id}><a href={`${root}/${item.id}`}>{label(item.basis)} · {item.scope === 'dossier' ? 'Evidence dossier' : 'Financial report'}</a>
        <time>{timestamp(item.created_at)}</time></li>)}</ul> : <State kind="empty">No saved reports.</State>}
      <Pagination url={root} offset={offset} next={saved.next_offset} />
    </section></>;
  }
  const section = typeof query.section === 'string' && Object.hasOwn(columns, query.section) ? query.section : 'findings';
  const data = await financial<SavedReport>(org, href(`reports/${reportId}`, {section,offset}));
  const available = data.scope === 'dossier' ? ['dossier'] as const : ['executive', 'findings', 'recovery'] as const;
  return <>
    <section>
      <a href={root}>Saved reports</a>
      <h2>{label(data.basis)} {data.scope === 'dossier' ? 'evidence dossier' : 'financial report'}</h2>
      <p className="fin-context">Saved {timestamp(data.created_at)} · Decisions through {timestamp(data.cutoff)}</p>
      {data.run ? <><p>Reporting date {data.run.reporting_date} · Rule set {data.run.rule_version}</p>
        <p className="ds-reference fin-break">SHA-256 {data.run.source_sha256}</p></> : <State kind="empty">No detection run was available.</State>}
      <dl className="fin-metrics">{Object.entries(data.totals).map(([key,val]) =>
        <div key={key}><dt>{label(key)}</dt><dd>{monetary.has(key) ? money(val == null ? null : String(val)) : scalar(val)}</dd></div>)}</dl>
    </section>
    <section><h2>Download report</h2><ul className="fin-record-list">{available.map(kind =>
      <li key={kind}><strong>{kinds[kind]}</strong><span>{['pdf','csv'].map(format =>
        <a key={format} className="fin-download" href={href(`${endpoint}/${reportId}/download`,{kind,format})}
          aria-label={`${kinds[kind]} ${format.toUpperCase()}`}>{format.toUpperCase()}</a>)}</span></li>)}</ul>
    </section>
    {data.comparison && <section><h2>Detection-run comparison</h2>
      <p>{data.comparison.reporting_date} · Rule set {data.comparison.rule_version}</p>
      <p className="ds-reference fin-break">SHA-256 {data.comparison.source_sha256}</p>
      <dl className="fin-metrics">{['finding_count','suspected_revenue_exposure','outstanding_receivables'].map(key =>
        <div key={key}><dt>{label(key)}</dt><dd>{scalar(data.run?.summary[key])} / {scalar(data.comparison?.summary[key])}</dd></div>)}</dl>
    </section>}
    <section><h2>Finding breakdown</h2><div className="fin-filters">{Object.entries(data.groups).map(([group,values]) =>
      <div key={group}><h3>{label(group)}</h3><dl>{Object.entries(values).map(([key,value]) => <div key={key}><dt>{label(key)}</dt><dd>{value}</dd></div>)}</dl></div>)}</div>
      <h3>Open investigation aging</h3><dl className="fin-metrics">{Object.entries(data.investigation_aging ?? {}).map(([key,value]) =>
        <div key={key}><dt>{key}</dt><dd>{value}</dd></div>)}</dl>
      <h3>Department exposure</h3><dl className="fin-metrics">{Object.entries(data.department_exposure).map(([key,value]) =>
        <div key={key}><dt>{key}</dt><dd>{money(value)}</dd></div>)}</dl>
    </section>
    <section><h2>Import quality and freshness</h2><p>Most recent accepted import {timestamp(data.import_quality.latest_accepted_at)}</p>
      <dl className="fin-metrics">{Object.entries(data.import_quality.outcomes).map(([key,value]) => <div key={key}><dt>{label(key)}</dt><dd>{value}</dd></div>)}</dl>
    </section>
    {Boolean(data.recovery_exceptions?.length) && <section><h2>Unresolved settlement exceptions</h2>
      <ul className="fin-record-list">{data.recovery_exceptions?.map(row => <li key={row.id}>
        <strong>{row.allocation_ref}</strong><span>{label(row.reason ?? row.warning ?? '')}</span></li>)}</ul>
    </section>}
    <section><h2>Supporting records</h2><nav className="fin-pagination" aria-label="Report sections">
      {Object.entries(data.counts).map(([key,count]) => <a key={key} aria-current={key === section ? 'page' : undefined}
        href={href(`${root}/${reportId}`,{section:key})}>{label(key)} ({count})</a>)}</nav>
      {data.items.length ? <div className="ds-table-scroll" tabIndex={0} role="region" aria-label={label(section)}>
        <table className="ds-table fin-table"><caption className="ds-sr">{label(section)}</caption>
          <thead><tr>{columns[section].map(key => <th scope="col" key={key}>{label(key)}</th>)}</tr></thead>
          <tbody>{data.items.map((item,i) => <tr key={i}>{columns[section].map(key =>
            <td key={key}>{key === 'subject_reference' ? <a href={href(`/workspace/${org}/findings/${item.finding_id}`,{run:data.run?.run_id})}>{scalar(item[key])}</a> :
              ['report_exposure','confirmed_amount','amount','net_amount'].includes(key) ? money(item[key] == null ? null : String(item[key])) :
              scalar(item[key])}</td>)}</tr>)}</tbody>
        </table></div> : <State kind="empty">No records in this section.</State>}
      <Pagination url={`${root}/${reportId}`} section={section} offset={offset} next={data.next_offset} />
    </section>
  </>;
}

export async function Audit({ org, query }: ViewProps) {
  const offset = typeof query.offset === 'string' && /^\d+$/.test(query.offset) ? query.offset : '0';
  const data = await financial<Page<Activity>>(org, href('audit',{offset}));
  return <section><h2>Organization activity</h2>{data.items.length ? <ol className="fin-record-list">
    {data.items.map(event => <li key={event.id}><div><strong>{label(event.action)}</strong>
      <p>{event.email} · <time>{timestamp(event.occurred_at)}</time></p>
      <dl>{Object.entries(event.detail).map(([name,val]) =>
        <div className="fin-break" key={name}><dt>{label(name)}</dt><dd>{scalar(val)}</dd></div>)}</dl></div>
      {event.finding_id && <a href={`/workspace/${org}/findings/${event.finding_id}`}>Open case</a>}</li>)}
    </ol> : <State kind="empty">No audit events are recorded.</State>}
    <Pagination url={`/workspace/${org}/audit`} offset={offset} next={data.next_offset} />
  </section>;
}
