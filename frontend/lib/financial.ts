import 'server-only';
import { notFound, redirect } from 'next/navigation';
import { sessionCookie } from './session';

export async function financial<T>(organization: number, path: string): Promise<T> {
  const cookie = await sessionCookie();
  if (!cookie) redirect('/login');
  const result = await fetch(`${process.env.INTERNAL_API_ORIGIN ?? 'http://127.0.0.1:8000'}/workspace/organizations/${organization}/${path}`, {
    headers: { cookie }, cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(15000),
  });
  if (result.status === 401) redirect('/login');
  if (result.status === 404) notFound();
  if (!result.ok) throw new Error('Financial workspace request failed');
  return result.json() as Promise<T>;
}
