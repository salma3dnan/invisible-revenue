'use client';

import { useEffect, useId, useRef, type ComponentProps, type ReactNode } from 'react';

export const classifications = {
  exposure: 'Suspected revenue exposure',
  cash: 'Unallocated cash',
  receivable: 'Outstanding receivables',
  control: 'Financial control exception',
  recovered: 'Verified recovered revenue',
} as const;

export type Classification = keyof typeof classifications;
export type Finding = {
  reference: string;
  title: string;
  source: string;
  category: Classification;
  minorUnits: number;
  severity: 'High' | 'Medium' | 'Low';
  status: 'Open' | 'In review' | 'Verified';
};

const myr = new Intl.NumberFormat('en-MY', { style: 'currency', currency: 'MYR', currencyDisplay: 'code' });

export function Money({ minorUnits }: { minorUnits: number }) {
  return <span className="ds-money">{myr.format(minorUnits / 100)}</span>;
}

export function Indicator({ tone, children }: { tone: string; children: ReactNode }) {
  return <span className="ds-indicator" data-tone={tone}>{children}</span>;
}

export function Button({ variant = 'secondary', className = '', ...props }:
  ComponentProps<'button'> & { variant?: 'primary' | 'secondary' }) {
  return <button type="button" {...props} className={`ds-button ${className}`} data-variant={variant} />;
}

export function Shell({ children, sections, note }: {
  children: ReactNode; sections: readonly { href: string; label: string; current?: boolean }[]; note?: string;
}) {
  return <div className="ds-shell">
    <a className="ds-skip" href="#showcase-main">Skip to content</a>
    <aside className="ds-sidebar" aria-label="Workspace navigation">
      <a className="ds-brand" href="/">Invisible Revenue<span>.</span></a>
      <span className="ds-brand-caption">Financial Intelligence Archive</span>
      <nav aria-label="Workspace sections">
        {sections.map(({ href, label, current }) => <a href={href} key={href} aria-current={current ? "page" : undefined}>{label}</a>)}
      </nav>
      {note && <p className="ds-sidebar-note">{note}</p>}
    </aside>
    <main id="showcase-main" tabIndex={-1} className="ds-content">{children}</main>
  </div>;
}

export function Breadcrumbs({ current = "Design system" }: { current?: string }) {
  return <nav aria-label="Breadcrumb" className="ds-breadcrumb"><ol>
    <li><a href="/">Invisible Revenue</a></li><li aria-current="page">{current}</li>
  </ol></nav>;
}

export function PageHeader({ title, subtitle, note }: { title: string; subtitle: string; note?: string }) {
  return <header id="overview" className="ds-header">
    <Breadcrumbs current={title} />
    <div className="ds-header-title"><div><h1>{title}</h1><p>{subtitle}</p></div>
      {note && <p className="ds-demo">{note}</p>}
    </div>
  </header>;
}

export function Metric({ category, minorUnits }: { category: Classification; minorUnits: number }) {
  return <div className="ds-metric" data-tone={category}>
    <dt>{classifications[category]}</dt><dd><Money minorUnits={minorUnits} /></dd>
  </div>;
}

export function Field({ label, error, children }: {
  label: string; error?: string; children: (props: { id: string; 'aria-describedby'?: string; 'aria-invalid'?: true }) => ReactNode;
}) {
  const id = useId();
  return <div className="ds-field">
    <label htmlFor={id}>{label}</label>
    {children({ id, 'aria-describedby': error ? `${id}-error` : undefined, 'aria-invalid': error ? true : undefined })}
    {error && <p id={`${id}-error`} className="ds-validation" role="alert">{error}</p>}
  </div>;
}

export function Panel({ open, onClose, title, children, drawer = false }: {
  open: boolean; onClose: () => void; title: string; children: ReactNode; drawer?: boolean;
}) {
  const element = useRef<HTMLDialogElement>(null);
  const id = useId();
  useEffect(() => {
    const dialog = element.current;
    if (open && !dialog?.open) dialog?.showModal();
    if (!open && dialog?.open) dialog.close();
  }, [open]);
  return <dialog ref={element} aria-labelledby={id} onClose={onClose}
    className={drawer ? 'ds-dialog ds-drawer' : 'ds-dialog'}>
    <div className="ds-panel-heading"><h2 id={id}>{title}</h2>
      <form method="dialog"><Button autoFocus>Close</Button></form>
    </div>
    {children}
  </dialog>;
}

export function Evidence({ finding }: { finding: Finding }) {
  return <div className="ds-evidence">
    <p className="ds-reference">{finding.reference}</p>
    <h3>{finding.title}</h3>
    <dl>
      <div><dt>Source</dt><dd>{finding.source}</dd></div>
      <div><dt>Classification</dt><dd>{classifications[finding.category]}</dd></div>
      <div><dt>Amount</dt><dd><Money minorUnits={finding.minorUnits} /></dd></div>
      <div><dt>Investigation status</dt><dd><Indicator tone={finding.status}>{finding.status}</Indicator></dd></div>
    </dl>
  </div>;
}

export function FindingCard({ finding, onOpen }: { finding: Finding; onOpen: () => void }) {
  return <article className="ds-finding-card">
    <p className="ds-reference">{finding.reference}</p>
    <h3>{finding.title}</h3>
    <p>{classifications[finding.category]}</p>
    <div><Money minorUnits={finding.minorUnits} /><Button onClick={onOpen}>View evidence</Button></div>
  </article>;
}

export function FindingTable({ rows, onOpen, descending, onSort }: {
  rows: Finding[]; onOpen: (row: Finding) => void; descending: boolean; onSort: () => void;
}) {
  return <div className="ds-table-scroll" tabIndex={0} role="region" aria-label="Scrollable findings">
    <table className="ds-table">
      <caption className="ds-sr">Synthetic findings</caption>
      <thead><tr>
        <th scope="col">Finding</th><th scope="col">Classification</th><th scope="col">Severity</th>
        <th scope="col">Status</th>
        <th scope="col" className="ds-number" aria-sort={descending ? 'descending' : 'ascending'}>
          <button type="button" onClick={onSort}>Amount {descending ? '↓' : '↑'}</button>
        </th>
      </tr></thead>
      <tbody>{rows.map((item) => <tr key={item.reference}>
        <th scope="row"><button type="button" onClick={() => onOpen(item)}>{item.title}</button>
          <small className="ds-reference">{item.reference}</small>
          <small className="ds-mobile-class">{classifications[item.category]}</small></th>
        <td>{classifications[item.category]}</td>
        <td><Indicator tone={item.severity}>{item.severity}</Indicator></td>
        <td><Indicator tone={item.status}>{item.status}</Indicator></td>
        <td className="ds-number"><Money minorUnits={item.minorUnits} /></td>
      </tr>)}</tbody>
    </table>
  </div>;
}

export function State({ kind, children }: { kind: 'empty' | 'loading' | 'error'; children: ReactNode }) {
  return <div className="ds-state" data-kind={kind} role={kind === 'error' ? 'alert' : 'status'}
    aria-busy={kind === 'loading' || undefined}>{children}</div>;
}
