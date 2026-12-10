import { Indicator, State } from './archive';
import { Choice, FieldInput, ImportForm, SubmitForm, TextArea } from './financial-forms';
import { financial } from '../lib/financial';
import { label, money, timestamp, type Activity, type Dossier, type Finding, type Overview, type Page,
  type RecordData, type Recovery, type Run } from '../lib/financial-types';

export type Params = Record<string, string | string[] | undefined>;
export type ViewProps = { org: number; owner: boolean; query: Params };
const base = (org: number) => `/workspace/${org}`;
const api = (org: number) => `/api/financial/${org}`;
const short = (id: string) => id.slice(0, 10).toUpperCase();
const item = (query: Params, key: string) => typeof query[key] === 'string' ? query[key] : undefined;
const recordLabels = ['customers', 'contracts', 'contract_amendments', 'contract_renewals', 'billing_schedules',
  'service_deliveries', 'invoices', 'invoice_discounts', 'discount_approvals', 'credit_notes',
  'payments', 'payment_allocations', 'findings'];

export function href(path: string, fields: Record<string, string | number | undefined | null>) {
  const search = new URLSearchParams();
  for (const [key, val] of Object.entries(fields)) if (val !== null && val !== undefined && val !== '') search.set(key, String(val));
  return search.size ? `${path}?${search}` : path;
}

function selections<K extends string>(query: Params, keys: K[]): Record<K, string | undefined> {
  return Object.fromEntries(keys.map((key) => [key, item(query, key)])) as Record<K, string | undefined>;
}

function caseLink(org: number, finding: Pick<Finding, 'finding_id' | 'run_id'>) {
  return href(`${base(org)}/findings/${finding.finding_id}`, { run: finding.run_id });
}

function Pager({ path, values, next }: { path: string; values: Record<string, string | undefined>; next: number | null }) {
  const current = Number(values.offset) || 0;
  if (!current && next === null) return null;
  return <nav aria-label="Pagination" className="fin-pagination">
    {current > 0 && <a href={href(path, { ...values, offset: Math.max(0, current - 25) })}>Previous</a>}
    <span>Page {Math.floor(current / 25) + 1}</span>
    {next !== null && next <= 100000 && <a href={href(path, { ...values, offset: next })}>Next</a>}
  </nav>;
}

function Empty({ children }: { children: React.ReactNode }) {
  return <State kind="empty">{children}</State>;
}

const ruleTitles: Record<string, string> = {
  A: 'Unbilled services', B: 'Contract underbilling', C: 'Unauthorized discounts', D: 'Payment reconciliation',
};
function findingName(finding: Pick<Finding, 'rule_code'>) {
  return ruleTitles[finding.rule_code.split('.')[0]] || label(finding.rule_code);
}

function RunNote({ run }: { run: Run }) {
  return <p className="fin-context">
    Reporting date <time>{run.reporting_date}</time> · Run <code>{short(run.run_id)}</code> · Rule set {run.rule_version} · {timestamp(run.detected_at)}
  </p>;
}

function FindingsTable({ org, rows, confirmedOnly = false }: { org: number; rows: Finding[]; confirmedOnly?: boolean }) {
  if (!rows.length) return <Empty>No findings match the current selection.</Empty>;
  return <div className="ds-table-scroll" role="region" aria-label="Findings register" tabIndex={0}>
    <table className="ds-table fin-table"><caption className="ds-sr">Persisted financial findings</caption>
      <thead><tr><th scope="col">Investigation</th><th scope="col">Classification</th><th scope="col">Priority</th>
        <th scope="col">Status</th><th scope="col">Source and date</th><th scope="col" className="ds-number">{confirmedOnly ? 'Confirmed amount' : 'Variance'}</th></tr></thead>
      <tbody>{rows.map((finding) => <tr key={finding.finding_id}>
        <th scope="row"><a href={caseLink(org, finding)}>{findingName(finding)}</a>
          <small className="ds-reference">{finding.subject_reference}</small></th>
        <td>{label(finding.classification)}</td>
        <td><Indicator tone={finding.priority}>{label(finding.priority)}</Indicator></td>
        <td>{label(finding.investigation_status)}</td>
        <td>{finding.evidence.source_references[0]?.source_file ?? label(finding.subject_table)}
          <small className="ds-reference">{finding.reporting_date}</small></td>
        <td className="ds-number fin-money">{money(confirmedOnly ? finding.confirmed_amount : finding.discrepancy)}</td>
      </tr>)}</tbody>
    </table>
  </div>;
}

function Timeline({ rows, org }: { rows: Activity[]; org: number }) {
  if (!rows.length) return <Empty>There is no investigation activity yet.</Empty>;
  return <ol className="fin-timeline">{rows.map((entry) =>
    <li key={entry.id}><time>{timestamp(entry.occurred_at)}</time><div>
      <strong>{entry.finding_id ? <a href={`${base(org)}/findings/${entry.finding_id}`}>{label(entry.action)}</a> : label(entry.action)}</strong>
      <p className="fin-byline">{entry.email}</p>
      {Object.entries(entry.detail).map(([name, value]) => value != null &&
        <p key={name}><span>{label(name)}</span> {String(value)}</p>)}
    </div></li>)}</ol>;
}

export async function Executive({ org }: ViewProps) {
  const data = await financial<Overview>(org, 'overview');
  const root = base(org);
  const controls: [string, string | null, string][] = [
    ['Suspected revenue exposure', data.suspected_exposure, `${root}/findings?classification=suspected_revenue_exposure`],
    ['Confirmed leakage', data.confirmed_exposure, `${root}/findings?scope=confirmed&run=all`],
    ['Verified recovered revenue', data.verified_recovery, `${root}/recovery`],
    ['Outstanding receivables', data.outstanding_receivables, `${root}/findings?module=D`],
    ['Unallocated cash', data.unallocated_cash, `${root}/findings?classification=unallocated_cash`],
  ];
  return <>
    {data.run ? <RunNote run={data.run} /> : <section><Empty><strong>No completed detection run</strong>
      <p>Import financial records, then execute the detection rules for a reporting date.</p>
      <a href={`${root}/imports`}>Open data imports</a></Empty></section>}
    <section className="fin-executive" aria-labelledby="position"><div><h2 id="position">Financial position</h2>
      <p className="fin-help">Open investigations <strong>{data.open_investigations}</strong></p>
      <p className="fin-help">Latest accepted import <time>{timestamp(data.latest_import_at)}</time></p></div>
      <dl className="fin-metrics">{controls.map(([name, value, target]) => <div key={name}>
        <dt><a href={target}>{name}</a></dt><dd className="fin-money">{money(value)}</dd></div>)}</dl>
    </section>
    <section><h2>Exception categories</h2>{data.categories.length ? <ul className="fin-record-list">
      {data.categories.map(({classification, count}) => <li key={classification}>
        <a href={href(`${root}/findings`, { classification })}>{label(classification)}</a><span>{count}</span>
      </li>)}</ul> : <Empty>No exception categories are available.</Empty>}</section>
    <section><h2>Priority investigations</h2><FindingsTable org={org} rows={data.priority_findings} /></section>
    <section><h2>Recent activity</h2><Timeline rows={data.recent_activity} org={org} /></section>
  </>;
}

export async function Findings({ org, query }: ViewProps) {
  const filters = selections(query, ['run', 'search', 'module', 'classification', 'priority', 'status', 'scope', 'sort', 'offset']);
  const [data, runs] = await Promise.all([
    financial<Page<Finding> & { run_id: string | null }>(org, href('findings', filters)),
    financial<Page<Run>>(org, 'runs?limit=30'),
  ]);
  const target = `${base(org)}/findings`;
  const active = runs.items.find((run) => run.run_id === data.run_id);
  const confirmedOnly = filters.scope === 'confirmed';
  return <section>
    {confirmedOnly && <p className="fin-context">Confirmed amounts are shown with the reviewed observation.</p>}
    {active ? <RunNote run={active} /> : <p className="fin-context">{data.run_id === 'all' ? (confirmedOnly ? 'All detection runs.' : 'Most recent observation per investigation across all runs.') : 'No run selected.'}</p>}
    <form method="get" action={target} className="fin-form fin-filters">
      {confirmedOnly && <input type="hidden" name="scope" value="confirmed" />}
      <FieldInput title="Search reference or rule" name="search" defaultValue={filters.search} required={false} />
      <Choice title="Detection run" name="run" defaultValue={filters.run} required={false}
        options={[{value:'', text:confirmedOnly ? 'All reviewed observations' : 'Latest run'}, {value:'all', text:'All detection runs'}, ...runs.items.map((run) =>
          ({value:run.run_id, text:`${run.reporting_date} · ${short(run.run_id)}`}))]} />
      <Choice title="Module" name="module" defaultValue={filters.module} required={false}
        options={[{value:'',text:'All modules'}, ...Object.entries(ruleTitles).map(([value,text])=>({value,text}))]} />
      <Choice title="Classification" name="classification" defaultValue={filters.classification} required={false}
        options={choices(['suspected_revenue_exposure','payment_reconciliation_exception','outstanding_receivable',
          'unallocated_cash','invoice_overpayment','possible_duplicate_payment'], 'All classifications')} />
      <Choice title="Priority" name="priority" defaultValue={filters.priority} required={false}
        options={choices(['critical','high','medium','low'], 'All priorities')} />
      <Choice title="Status" name="status" defaultValue={filters.status} required={false}
        options={choices(['open','in_review','confirmed','dismissed','closed'], 'All statuses')} />
      <Choice title="Sort by" name="sort" defaultValue={filters.sort ?? 'priority'} options={choices(['priority','amount','date'])} />
      <div className="fin-actions"><button className="ds-button" data-variant="primary">Apply filters</button><a href={target}>Clear</a></div>
    </form>
    <FindingsTable org={org} rows={data.items} confirmedOnly={confirmedOnly} />
    <Pager path={target} values={filters} next={data.next_offset} />
  </section>;
}

function choices(values: string[], empty?: string) {
  return [...(empty ? [{value:'',text:empty}] : []), ...values.map((value) => ({ value, text: label(value) }))];
}

function Document({ title, data }: { title: string; data: RecordData }) {
  return <article className="fin-document">
    <h3>{title}</h3><dl>{Object.entries(data).map(([key,value]) => value != null &&
      <div key={key}><dt>{label(key)}</dt><dd className={key.includes('amount') ? 'fin-money' : undefined}>
        {key.includes('amount') ? money(String(value)) : typeof value === 'object' ? JSON.stringify(value) : String(value)}</dd></div>)}</dl>
  </article>;
}

function ReviewForms({ data, endpoint, selected }: { data: Dossier; endpoint: string; selected: number }) {
  const observation = data.observation;
  const source = observation.evidence.source_references[selected];
  const historical = observation.run_id !== data.observations[0]?.run_id;
  return <div className="fin-review-forms">
    {data.transitions.length > 0 && !historical && <details open><summary>Review decision</summary>
      <SubmitForm endpoint={endpoint + '/transition'} action="Record decision">
        <input type="hidden" name="run_id" value={observation.run_id} />
        <Choice title="Next status" name="status" options={choices(data.transitions)} />
        {data.transitions.includes('confirmed') && <FieldInput title="Confirmed amount in MYR (for confirmation)" name="confirmed_amount"
          type="number" min="0" step="0.01" max={observation.suspected_exposure} defaultValue={observation.suspected_exposure} required={false} />}
        <TextArea title="Decision reason" name="reason" />
      </SubmitForm></details>}
    <details><summary>Assignment and due date</summary><SubmitForm endpoint={endpoint + '/assignment'} action="Update assignment">
      <Choice title="Assignee" name="assignee_id" required={false} defaultValue={String(data.review?.assignee_id ?? '')}
        options={[{ value:'', text:'Unassigned' }, ...data.reviewers.map((row)=>({value:String(row.id),text:row.email}))]} />
      <FieldInput title="Due date" type="date" name="due_on" defaultValue={data.review?.due_on} required={false} />
    </SubmitForm></details>
    <details><summary>Analyst notes</summary><SubmitForm endpoint={endpoint + '/notes'} action="Save note">
      <TextArea title="Analyst note" name="text" />
    </SubmitForm></details>
    {source && <details><summary>Evidence review</summary><SubmitForm endpoint={endpoint + '/evidence-review'} action="Save evidence review">
      <input type="hidden" name="run_id" value={observation.run_id} /><input type="hidden" name="source" value={source.table} />
      <input type="hidden" name="reference" value={source.reference} />
      <p className="fin-help">{label(source.table)} · {source.reference}</p><TextArea title="Evidence assessment" name="text" />
    </SubmitForm></details>}
    {data.case.investigation_status === 'confirmed' && <>
      <details><summary>Corrective action</summary><SubmitForm endpoint={endpoint + '/corrections'} action="Record corrective action">
        <TextArea title="Action taken" name="description" />
        <FieldInput title="Corrective invoice reference (optional)" name="invoice_ref" required={false} />
      </SubmitForm></details>
      {data.corrections.some((action) => action.invoice_ref) && <details><summary>Verify recovery</summary>
        <SubmitForm endpoint={endpoint + '/recoveries'} action="Verify recovery" success="Recovery verified from the payment allocation.">
          <Choice title="Corrective invoice" name="correction_id" options={data.corrections.filter((action) => action.invoice_ref)
            .map((action) => ({value:String(action.id),text:action.invoice_ref!}))}/>
          <FieldInput title="Payment allocation reference" name="allocation_ref" />
          <TextArea title="Settlement verification notes" name="attestation" />
        </SubmitForm></details>}
    </>}
  </div>;
}

export async function EvidenceDossier({ org, owner, query, findingId }: ViewProps & { findingId: string }) {
  const requestedRun = item(query, 'run');
  const data = await financial<Dossier>(org, href(`findings/${findingId}`, { run: requestedRun }));
  const { observation, related } = data;
  const sources = observation.evidence.source_references;
  const parseIndex = (key: string, fallback: number) => {
    const index = Number(item(query, key));
    return Number.isInteger(index) && index >= 0 && index < sources.length ? index : fallback;
  };
  const selected = parseIndex('document', 0);
  const comparison = parseIndex('compare', -1);
  const root = `${base(org)}/findings/${findingId}`;
  const endpoint = `${api(org)}/findings/${findingId}`;
  const selectedSources = [...new Set([selected, comparison])].map((index) => sources[index]).filter(Boolean);
  const documents = await Promise.all(selectedSources.map((source) =>
    financial<RecordData>(org, href('records/document', { source: source.table, reference: source.reference }))));
  const archiveView = item(query, 'history') === '1';
  let history: Page<Activity> = { items: data.events, next_offset: null };
  if (archiveView) history = await financial<Page<Activity>>(org, href(`findings/${findingId}/history`, {offset:item(query,'offset')}));
  return <>
    <div className="fin-dossier-heading">
      <div><p className="ds-reference">CASE {short(findingId)} · {data.case.subject_reference}</p><h2>{findingName(data.case)}</h2>
        {related.customer && <p><a href={href(`${base(org)}/records`, { kind:'customers', reference:String(related.customer.reference) })}>
          {String(related.customer.name)}</a>{related.department && ` · ${related.department}`}</p>}
        {related.contract && <p><a href={href(`${base(org)}/records`, { kind:'contracts', reference:String(related.contract.reference) })}>
          Contract {String(related.contract.reference)}</a></p>}
      </div>
      <div><Indicator tone={data.case.investigation_status}>{label(data.case.investigation_status)}</Indicator><p>{label(observation.classification)}</p></div>
    </div>
    <p className="fin-context">{observation.reporting_date} · Version {observation.rule_version} · {timestamp(observation.detected_at)}</p>
    <div className="fin-dossier">
      <nav className="fin-evidence-index" aria-label="Case evidence">
        <h3>Evidence index</h3>
        {sources.map((source, index) => <div key={`${source.table}-${source.reference}`}>
          <a aria-current={selected === index ? 'true' : undefined} href={href(root, {run:observation.run_id, document:index})}>
            {label(source.table)} <span className="ds-reference">{source.reference}</span></a>
          {selected !== index && <a className="fin-compare" href={href(root, { run:observation.run_id, document:selected, compare:index })}>Compare</a>}
        </div>)}
        <h3>Observations</h3>
        <ul>{data.observations.map((run) => <li key={run.run_id}><a href={href(root, {run:run.run_id})}>
          {run.reporting_date} · {short(run.run_id)}</a></li>)}</ul>
      </nav>
      <div className="fin-dossier-record">
        <h3>Source documents</h3>
        {!documents.length && <Empty>No source documents are attached to this observation.</Empty>}
        <div className={documents.length > 1 ? 'fin-document-comparison' : undefined}>
          {documents.map((record, i) => {
            const evidence = selectedSources[i];
            return <Document key={`${evidence.table}-${evidence.reference}`} title={label(evidence.table)}
              data={{ ...record, observed_source_file: evidence.source_file, observed_source_row: evidence.source_row, observed_sha256: evidence.source_sha256 }} />;
          })}
        </div>
        {data.case.rule_code === 'A.UNBILLED' && <p className="fin-help">The selected observation contains no valid invoice for this billing obligation.</p>}
        <h3>Calculation</h3>
        <p>{observation.evidence.explanation}</p>
        <dl className="fin-facts">
          <div><dt>Expected</dt><dd className="fin-money">{money(observation.expected_amount)}</dd></div>
          <div><dt>Actual</dt><dd className="fin-money">{money(observation.actual_amount)}</dd></div>
          <div><dt>Variance</dt><dd className="fin-money">{money(observation.discrepancy)}</dd></div>
          <div><dt>Suspected exposure</dt><dd className="fin-money">{money(observation.suspected_exposure)}</dd></div>
        </dl>
        <details><summary>Calculation inputs</summary><Document title="Recorded inputs" data={observation.evidence.calculation_inputs} /></details>
        <p className="fin-help">{observation.evidence.recommended_action}</p>
        <p className="fin-help">Priority {label(observation.priority).toLowerCase()} · {observation.evidence.priority_explanation}</p>
      </div>
      <aside className="fin-case-review" aria-label="Investigation review">
        <h3>Investigation</h3>
        <dl className="fin-facts">
          <div><dt>Assignee</dt><dd>{data.reviewers.find((person)=>person.id === data.review?.assignee_id)?.email ?? 'Unassigned'}</dd></div>
          <div><dt>Due date</dt><dd>{data.review?.due_on ?? '—'}</dd></div>
          <div><dt>Confirmed amount</dt><dd className="fin-money">{money(data.review?.confirmed_amount)}</dd></div>
          <div><dt>Verified recovery</dt><dd className="fin-money">{money(data.verified_total)}</dd></div>
        </dl>
        {owner ? <ReviewForms key={`${observation.run_id}-${selected}-${data.case.investigation_status}`} data={data} endpoint={endpoint} selected={selected} />
          : <p className="fin-help">Owner permission is required to update investigations.</p>}
      </aside>
    </div>
    <section><h2>Corrective actions and recoveries</h2>
      {!data.corrections.length && <Empty>No corrective actions have been recorded.</Empty>}
      <ul className="fin-record-list">{data.corrections.map((entry) => <li key={entry.id}><span>{entry.description}</span>
        {entry.invoice_ref && <span className="ds-reference">{entry.invoice_ref}</span>}</li>)}</ul>
      <RecoveryRows org={org} rows={data.recoveries} />
    </section>
    <section><h2>Investigation history</h2><Timeline rows={history.items} org={org} />
      <p><a href={href(`${base(org)}/reports`, {finding: data.case.finding_id, run: observation.run_id})}>
        Open dossier reporting</a></p>
      {!archiveView && data.events.length === 20 && <a href={href(root, {run:observation.run_id, history:1})}>Browse full history</a>}
      {archiveView && <Pager path={root} values={{run:observation.run_id,history:'1',offset:item(query,'offset')}} next={history.next_offset} />}
    </section>
  </>;
}

function RecoveryRows({ org, rows }: { org: number; rows: Recovery[] }) {
  if (!rows.length) return <Empty>No recovery events are verified.</Empty>;
  return <ul className="fin-record-list">{rows.map((entry) => <li key={entry.id}>
    <a href={`${base(org)}/findings/${entry.finding_id}`}>{entry.allocation_ref} · {entry.settled_on}</a>
    <span className="fin-money">{money(entry.net_amount ?? entry.amount)}</span></li>)}</ul>;
}

export async function RecoveryRegister({ org, query, owner }: ViewProps) {
  const values = selections(query, ['offset']);
  const data = await financial<Page<Recovery> & { confirmed_amount:string; verified_amount:string; remaining_amount:string }>(
    org, href('recoveries', values));
  const after = typeof query.after === 'string' && /^\d+$/.test(query.after) ? query.after : '0';
  const reconciliation = await financial<{items:{id:number; allocation_ref:string; status:string; reason?:string; warning?:string;
    pending_amount:string}[]; next_after:number|null}>(org, href('reconciliation',{after}));
  return <>
    <section><h2>Recovery position</h2><dl className="fin-metrics">
      <div><dt>Confirmed recoverable amount</dt><dd className="fin-money">{money(data.confirmed_amount)}</dd></div>
      <div><dt>Verified recovered revenue</dt><dd className="fin-money">{money(data.verified_amount)}</dd></div>
      <div><dt>Remaining confirmed exposure</dt><dd className="fin-money">{money(data.remaining_amount)}</dd></div>
    </dl></section>
    <section><h2>Verified settlement register</h2>
      <p className="fin-help">Only reviewed payment allocations against documented corrective invoices appear here.</p>
      <RecoveryRows org={org} rows={data.items} /><Pager path={`${base(org)}/recovery`} values={values} next={data.next_offset} />
    </section>
    <section><h2>Settlement reconciliation</h2>
      {owner && <SubmitForm endpoint={`${api(org)}/reconciliation`} action="Reconcile this batch" success="Settlement evidence reviewed.">
        <input type="hidden" name="after" value={after} />
      </SubmitForm>}
      <ul className="fin-record-list">{reconciliation.items.map(row =>
        <li key={row.id}><strong>{row.allocation_ref}</strong><span>{label(row.status)} · {label(row.reason ?? row.warning ?? '')}
          {row.pending_amount !== '0.00' && ` · ${money(row.pending_amount)}`}</span></li>)}</ul>
      {reconciliation.next_after !== null && <a href={href(`${base(org)}/recovery`,{after:reconciliation.next_after})}>Next reconciliation batch</a>}
    </section>
  </>;
}

export async function Records({ org, query }: ViewProps) {
  const kind = item(query, 'kind') === 'contracts' ? 'contracts' : 'customers';
  const reference = item(query, 'reference');
  const documentSource = item(query, 'source');
  const relationship = item(query, 'relationship') ?? (kind === 'customers' ? 'contracts' : 'customers');
  const target = `${base(org)}/records`;
  const values = { kind, ...selections(query, ['search','offset','reference','relationship']) };
  if (!reference) {
    const data = await financial<Page<RecordData>>(org, href('records', values));
    return <section><h2>{label(kind)}</h2>
      <form className="fin-form fin-filters" method="get" action={target}>
        <Choice title="Record type" name="kind" options={choices(['customers','contracts'])} defaultValue={kind} />
        <FieldInput title="Search records" name="search" required={false} defaultValue={values.search} />
        <button className="ds-button" data-variant="primary">Search</button>
      </form>
      {!data.items.length && <Empty>No matching financial records.</Empty>}
      <ul className="fin-record-list">{data.items.map((row) => <li key={String(row.id)}>
        <a href={href(target, {kind, reference:String(row.reference)})}>{String(row.name ?? row.reference)}</a>
        <span className="ds-reference">{row.amount ? money(String(row.amount)) : String(row.reference)}</span>
      </li>)}</ul><Pager path={target} values={values} next={data.next_offset} />
    </section>;
  }
  const record = await financial<RecordData>(org, href('records/document', {source:documentSource ?? kind, reference}));
  if (documentSource) return <section><a href={target}>Back to financial records</a><Document title={label(documentSource)} data={record} /></section>;
  const data = await financial<Page<RecordData | Finding>>(org, href('records/related', { ...values, relationship }));
  return <section>
    <a href={href(target, { kind })}>Back to {kind}</a>
    <Document title={String(record.name ?? record.reference)} data={record} />
    <h2>Related records</h2>
    <form className="fin-form fin-filters" method="get" action={target}>
      <input type="hidden" name="kind" value={kind}/><input type="hidden" name="reference" value={reference}/>
      <Choice title="Relationship" name="relationship" defaultValue={relationship}
        options={choices(recordLabels.filter((option) => option !== kind))} />
      <button className="ds-button" data-variant="primary">Show related records</button>
    </form>
    {relationship === 'findings' ? <FindingsTable org={org} rows={data.items as Finding[]} /> :
      <>{!data.items.length && <Empty>No related {label(relationship).toLowerCase()}.</Empty>}
        <ul className="fin-record-list">{(data.items as RecordData[]).map((row) => <li key={String(row.reference)}>
          <a href={href(target, {kind, reference:String(row.reference), source:relationship})}>{String(row.name ?? row.reference)}</a>
          <span className="ds-reference">{row.amount ? money(String(row.amount)) : String(row.status ?? '')}</span>
        </li>)}</ul></>}
    <Pager path={target} values={{...values, relationship}} next={data.next_offset}/>
  </section>;
}

type ImportBatch = { reference: string; source_file: string; status: string; recorded_on: string; source_type: string | null; source_digest: string };
type Quality = { invoice_lines: RecordData; payment_allocations: RecordData; batch_counts: RecordData };
export async function Imports({ org, owner, query }: ViewProps) {
  const values = selections(query, ['offset']);
  const batch = item(query, 'batch');
  const [data, quality] = await Promise.all([
    financial<Page<ImportBatch> & {sources: string[]}>(org, href('imports', values)),
    financial<Quality>(org, 'imports/quality'),
  ]);
  const errors = batch ? await financial<Page<{reference: string; source_row: number; status: string}>>(org,
    href('imports/errors', {reference:batch})) : null;
  return <>
    <section><h2>Validate and import</h2>
      {owner ? <ImportForm endpoint={`${api(org)}/imports`} sources={data.sources} /> :
        <Empty>Only organization owners can import financial records.</Empty>}
    </section>
    <section><h2>Data quality controls</h2><div className="fin-paired">
      <Document title="Invoice lines" data={quality.invoice_lines} />
      <Document title="Payment allocations" data={quality.payment_allocations} />
    </div></section>
    {errors && <section><h2>Rejected rows</h2><ul className="fin-record-list">{errors.items.map((row) =>
      <li key={row.reference}><span>Row {row.source_row}</span><span>{label(row.status)}</span></li>)}</ul>
      {!errors.items.length && <Empty>No retained row errors for this batch.</Empty>}</section>}
    <section><h2>Import history</h2>{!data.items.length && <Empty>No source files have been imported.</Empty>}
      <ul className="fin-record-list">{data.items.map((entry) => <li key={entry.reference}>
        <div><strong>{entry.source_file}</strong><p className="fin-help">{entry.source_type && label(entry.source_type)} · {entry.recorded_on}</p>
          <p className="ds-reference fin-break">{entry.source_digest}</p></div>
        <div>{entry.status === 'rejected' ?
          <a href={href(`${base(org)}/imports`, {batch:entry.reference,offset:values.offset})}>Inspect rejected rows</a> :
          <Indicator tone={entry.status}>{label(entry.status)}</Indicator>}</div></li>)}</ul>
      <Pager path={`${base(org)}/imports`} values={values} next={data.next_offset}/>
    </section>
  </>;
}

export async function Runs({ org, owner, query }: ViewProps) {
  const values = selections(query, ['offset']);
  const result = await financial<Page<Run> & {version: string; rules: Record<string,string>; recent_failures: Activity[]}>(org, href('runs', values));
  return <>
    <section><h2>Run detection</h2>
      {owner ? <SubmitForm endpoint={`${api(org)}/runs`} action="Run detection" success="Detection run complete.">
        <FieldInput title="Reporting date" name="as_of" type="date" defaultValue={new Date().toISOString().slice(0,10)} />
        <div className="fin-filters">
          <FieldInput title="Fallback billing grace days" name="fallback_billing_grace_days" type="number" min="0" max="3650" defaultValue={7} />
          <FieldInput title="Payment grace days" name="payment_grace_days" type="number" min="0" max="3650" defaultValue={30} />
          <FieldInput title="Discount allowance (basis points)" name="discount_limit_bps" type="number" min="0" max="10000" defaultValue={0} />
          <FieldInput title="Minimum variance in MYR" name="minimum_variance" type="number" min="0.01" step="0.01" defaultValue="0.01" />
        </div>
      </SubmitForm> : <Empty>Only organization owners can execute detection.</Empty>}
    </section>
    <section><h2>Run history</h2>{!result.items.length && <Empty>No runs have completed.</Empty>}
      {result.items.map((run) => <details className="fin-run" key={run.run_id}>
        <summary>{run.reporting_date} · {label(run.status)} · {run.summary.finding_count} findings</summary>
        <RunNote run={run} /><p className="ds-reference fin-break">SHA-256 {run.source_sha256}</p>
        <Document title="Run parameters" data={run.parameters} />
        <p><a href={href(`${base(org)}/findings`,{run:run.run_id})}>View run findings</a></p>
      </details>)}
      <Pager path={`${base(org)}/detection`} values={values} next={result.next_offset}/>
    </section>
    {result.recent_failures.length > 0 && <section><h2>Recent failed executions</h2>
      <Timeline org={org} rows={result.recent_failures} />
    </section>}
    <section><details><summary>Rule definitions · {result.version}</summary>
      <dl className="fin-facts">{Object.entries(result.rules).map(([code, detail]) => <div key={code}><dt>{code}</dt><dd>{detail}</dd></div>)}</dl>
    </details></section>
  </>;
}
