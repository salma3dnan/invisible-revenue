'use client';

import { useEffect, useState, type FormEvent } from 'react';
import { Button, Field } from './archive';

type Mode = 'login' | 'register' | 'organizations';
const copy = {
  login: 'Sign in',
  register: 'Create account',
  organizations: 'Create organization',
};

async function submitIdentity(endpoint: string, body: object) {
  const result = await fetch(`/api/account/${endpoint}`, {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body), cache: 'no-store',
  });
  if (!result.ok) {
    const data: { detail?: unknown } = await result.json().catch(() => ({}));
    throw new Error(typeof data.detail === 'string' ? data.detail : 'The account service is unavailable. Try again.');
  }
}

export function IdentityForm({ mode }: { mode: Mode }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState(false);
  useEffect(() => { setReady(true); }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const fields = Object.fromEntries(new FormData(event.currentTarget));
    setBusy(true);
    setError('');
    try {
      await submitIdentity(mode, fields);
      window.location.assign('/workspace');
    } catch (failure) {
      setError(failure instanceof Error ? failure.message : 'Could not complete the request.');
      setBusy(false);
    }
  }

  return <form className="ir-form" method="post" action={`/api/account/${mode}`} onSubmit={submit} aria-busy={busy}>
    {mode === 'organizations' ?
      <Field label="Organization name">{(field) => <input {...field} name="name" autoComplete="organization" required minLength={2} maxLength={120} />}</Field> :
      <>
        <Field label="Email address">{(field) => <input {...field} type="email" name="email" autoComplete="username" required maxLength={254} />}</Field>
        <Field label="Password">{(field) => <input {...field} type="password" name="password"
          aria-describedby={mode === 'register' ? 'password-help' : undefined}
          autoComplete={mode === 'register' ? 'new-password' : 'current-password'} required
          minLength={mode === 'register' ? 12 : undefined} maxLength={128} />}</Field>
        {mode === 'register' && <p id="password-help" className="ir-help">Use at least 12 characters.</p>}
      </>}
    {error && <p className="ir-error" role="alert">{error}</p>}
    <Button type="submit" variant="primary" disabled={busy || !ready}>{busy ? 'Please wait…' : copy[mode]}</Button>
  </form>;
}

export function UserMenu({ email }: { email: string }) {
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [ready, setReady] = useState(false);
  useEffect(() => { setReady(true); }, []);
  async function signOut() {
    setBusy(true);
    setError('');
    try {
      await submitIdentity('logout', {});
      window.location.replace('/login');
    } catch {
      setError('Sign-out failed. Try again.');
      setBusy(false);
    }
  }
  return <details className="ir-user-menu">
    <summary className="ds-button">Account</summary>
    <div><p>{email}</p><Button onClick={signOut} disabled={busy || !ready}>{busy ? 'Signing out…' : 'Sign out'}</Button>
      {error && <p className="ir-error" role="alert">{error}</p>}
    </div>
  </details>;
}
