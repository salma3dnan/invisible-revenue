import 'server-only';
import { cookies } from 'next/headers';
import { redirect } from 'next/navigation';

export type Organization = { id: number; name: string; role: 'owner' | 'member' };
type Session = { email: string; organizations: Organization[] };

export async function sessionCookie(): Promise<string> {
  const jar = await cookies();
  return ['__Host-ir_session', 'ir_session']
    .map((name) => jar.get(name))
    .filter((item) => item && /^[a-f0-9]{64}$/.test(item.value))
    .map((item) => `${item!.name}=${item!.value}`).join('; ');
}

export async function readSession(): Promise<Session | null> {
  const cookie = await sessionCookie();
  if (!cookie) return null;
  const result = await fetch(`${process.env.INTERNAL_API_ORIGIN ?? 'http://127.0.0.1:8000'}/identity/session`, {
    headers: { cookie }, cache: 'no-store', redirect: 'error', signal: AbortSignal.timeout(5000),
  });
  if (result.status === 401) return null;
  if (!result.ok) throw new Error('Session service unavailable');
  return result.json() as Promise<Session>;
}

export async function requireSession(): Promise<Session> {
  const session = await readSession();
  if (!session) redirect('/login');
  return session;
}
