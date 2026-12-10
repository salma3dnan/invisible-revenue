'use client';

import { useEffect, useState, type FormEvent, type ReactNode } from 'react';
import { Button, Field } from './archive';
import { label, type Page, type RecordData } from '../lib/financial-types';

type Result = { id?: string; accepted?: number; duplicate?: boolean; dry_run?: boolean; reused?: boolean; run_id?: string };
type Failure = { detail?: string | { message: string; reference?: string; errors?: {row: number; code: string}[] } };

async function post(path: string, payload: object): Promise<Result> {
  const response = await fetch(path, { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload), cache: 'no-store' });
  const data = await response.json().catch(() => ({}));
  if (response.status === 401) { window.location.assign('/login'); throw new Error('Session expired.'); }
  if (!response.ok) throw data as Failure;
  return data as Result;
}

function ErrorText({ failure }: { failure: Failure | null }) {
  if (!failure) return null;
  const detail = failure.detail;
  return <div role="alert" className="fin-error">
    {typeof detail === 'string' ? detail : detail?.message || 'The request could not be completed.'}
    {typeof detail === 'object' && detail.errors && <ul>{detail.errors.map(({row, code}) =>
      <li key={`${row}-${code}`}>Row {row} · {label(code)}</li>)}</ul>}
    {typeof detail === 'object' && detail.reference && <a href={`?batch=${encodeURIComponent(detail.reference)}`}>Open saved rejection evidence</a>}
  </div>;
}

const feedbackKey = () => `ir.financial-feedback:${location.pathname}${location.search}`;

function refreshWithFeedback(message: string) {
  try { sessionStorage.setItem(feedbackKey(), message); } catch { /* Persistence is optional. */ }
  window.location.reload();
}

export function MutationFeedback() {
  const [message, setMessage] = useState('');
  useEffect(() => {
    try {
      const key = feedbackKey();
      setMessage(sessionStorage.getItem(key) ?? '');
      sessionStorage.removeItem(key);
    } catch { /* The workspace still works with storage disabled. */ }
  }, []);
  return message ? <p role="status" className="fin-success">{message}</p> : null;
}

const numericFields = new Set(['after', 'assignee_id', 'correction_id', 'fallback_billing_grace_days', 'payment_grace_days', 'discount_limit_bps']);

export function SubmitForm({ endpoint, action, children, success = 'Saved.', resultPath }: {
  endpoint: string; action: string; children: ReactNode; success?: string; resultPath?: string;
}) {
  const [ready, setReady] = useState(false);
  const [busy, setBusy] = useState(false);
  const [failure, setFailure] = useState<Failure | null>(null);
  useEffect(() => { setReady(true); }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true); setFailure(null);
    const form = event.currentTarget;
    const values = Object.fromEntries([...new FormData(form)].map(([key, value]) =>
      [key, value === '' ? null : numericFields.has(key) ? Number(value) : value]));
    try {
      const result = await post(endpoint, values);
      if (resultPath && result.id) { window.location.assign(resultPath + encodeURIComponent(result.id)); return; }
      refreshWithFeedback(result.reused ? 'The identical detection run was reused.' : success);
    } catch (error) {
      setFailure(error as Failure);
    } finally { setBusy(false); }
  }

  return <form method="post" action={endpoint} className="fin-form" onSubmit={submit} aria-busy={busy}>
    {children}<ErrorText failure={failure} />
    <Button type="submit" variant="primary" disabled={!ready || busy}>{busy ? 'Working…' : action}</Button>
  </form>;
}

export function FieldInput({ title, name, type = 'text', defaultValue, required = true, min, max, step }: {
  title: string; name: string; type?: string; defaultValue?: string | number | null;
  required?: boolean; min?: string; max?: string; step?: string;
}) {
  return <Field label={title}>{(props) =>
    <input {...props} name={name} type={type} defaultValue={defaultValue ?? undefined} required={required}
      min={min} max={max} step={step} maxLength={120} />}</Field>;
}

export function TextArea({ title, name }: { title: string; name: string }) {
  return <Field label={title}>{(props) => <textarea {...props} name={name} required maxLength={2000} rows={3} />}</Field>;
}

export function Choice({ title, name, options, defaultValue, required = true }: {
  title: string; name: string; options: { value: string; text: string }[]; defaultValue?: string; required?: boolean;
}) {
  return <Field label={title}>{(props) => <select {...props} name={name} required={required} defaultValue={defaultValue}>
    {options.map(({value, text}) => <option key={value} value={value}>{text}</option>)}</select>}</Field>;
}

export function ImportForm({ endpoint, sources }: { endpoint: string; sources: string[] }) {
  const [ready, setReady] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [source, setSource] = useState(sources[0] ?? '');
  const [mapping, setMapping] = useState('');
  const [pending, setPending] = useState(false);
  const [preview, setPreview] = useState<Result | null>(null);
  const [failure, setFailure] = useState<Failure | null>(null);
  useEffect(() => { setReady(true); }, []);

  function clearPreview() { setPreview(null); setFailure(null); }
  async function submit(confirm: boolean) {
    if (!file) return;
    if (file.size > 10 * 1024 * 1024) { setFailure({ detail: 'Select a file no larger than 10 MiB.' }); return; }
    setPending(true); setFailure(null);
    try {
      const mapped: Record<string, string> = Object.create(null);
      for (const line of mapping.split('\n').filter((line) => line.trim())) {
        const [from, to, extra] = line.split('=').map((field) => field.trim());
        if (!from || !to || extra !== undefined) throw { detail: 'Use one source=target mapping per line.' };
        mapped[from] = to;
      }
      const content = await new Promise<string>((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(String(reader.result).split(',')[1]);
        reader.onerror = () => reject({ detail: 'The selected file could not be read.' });
        reader.readAsDataURL(file);
      });
      const result = await post(endpoint, { filename: file.name, table: source, content, mapping: mapped, confirm: confirm || null });
      if (confirm) {
        refreshWithFeedback(result.duplicate ? 'The file was already imported.' : `${result.accepted} rows imported.`);
      } else { setPreview(result); }
    } catch (error) {
      setFailure(error as Failure);
    } finally { setPending(false); }
  }

  return <form className="fin-form" method="post" action={endpoint} onSubmit={(event) => { event.preventDefault(); void submit(false); }} aria-busy={pending}>
    <fieldset disabled={pending}>
      <Field label="Financial source">{(props) => <select {...props} value={source} onChange={(event) => { setSource(event.target.value); clearPreview(); }}>
        {sources.map((name) => <option key={name} value={name}>{label(name)}</option>)}</select>}</Field>
      <Field label="CSV or Excel file">{(props) => <input {...props} type="file" accept=".csv,.xlsx"
        onChange={(event) => { setFile(event.target.files?.[0] ?? null); clearPreview(); }} />}</Field>
      <Field label="Column mapping (optional)">{(props) => <textarea {...props} value={mapping} rows={3}
        placeholder="Customer code=reference" onChange={(event) => { setMapping(event.target.value); clearPreview(); }} />}</Field>
      <p className="fin-help">Up to 10 MiB. Map one source heading per line using source=target.</p>
    </fieldset>
    <ErrorText failure={failure} />
    {preview && <p role="status" className="fin-success">{preview.duplicate ? 'This file has already been imported.' :
      `Preview passed. ${preview.accepted} rows can be imported.`}</p>}
    <div className="fin-actions">
      <Button type="submit" disabled={!ready || !file || pending}>{pending ? 'Checking…' : 'Validate file'}</Button>
      {preview && !preview.duplicate && <Button variant="primary" disabled={pending} onClick={() => void submit(true)}>Confirm import</Button>}
    </div>
  </form>;
}
