'use client';

import { useState } from 'react';
import { Field, Indicator, State } from '../../components/archive';
import { label, money } from '../../lib/financial-types';
import type snapshot from './snapshot.json';
import { modules } from './labels';

type Case = typeof snapshot.cases[number];

export function DemoFindings({ cases, filter = false }: { cases: Case[]; filter?: boolean }) {
  const [module, setModule] = useState('');
  const visible = cases.filter((item) => !module || item.module === module);
  return <>
    {filter && <div className="fin-filters">
      <Field label="Rule family">{(props) =>
        <select {...props} value={module} onChange={(event) => setModule(event.target.value)}>
          <option value="">All rule families</option>
          {Object.entries(modules).map(([key, name]) => <option key={key} value={key}>{name}</option>)}
        </select>}
      </Field>
      <p className="fin-help" role="status">{visible.length} {visible.length === 1 ? 'finding' : 'findings'}</p>
    </div>}
    {visible.length === 0 ? <State kind="empty">No findings match the selected rule family.</State> :
      <div className="ds-table-scroll" role="region" aria-label="Synthetic findings" tabIndex={0}>
        <table className="ds-table fin-table">
          <caption className="ds-sr">Synthetic findings</caption>
          <thead><tr><th scope="col">Investigation</th><th scope="col">Classification</th>
            <th scope="col">Priority</th><th scope="col" className="ds-number">Variance</th></tr></thead>
          <tbody>{visible.map((item) => <tr key={item.id}>
            <th scope="row"><a href={`/demo/findings/${item.id}`}>{modules[item.module] ?? label(item.rule_code)}</a>
              <small className="ds-reference">{item.subject_reference}</small></th>
            <td>{label(item.classification)}</td>
            <td><Indicator tone={item.priority}>{label(item.priority)}</Indicator></td>
            <td className="ds-number fin-money">{money(item.discrepancy)}</td>
          </tr>)}</tbody>
        </table>
      </div>}
  </>;
}
