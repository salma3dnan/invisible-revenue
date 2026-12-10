import Link from 'next/link';
import { redirect } from 'next/navigation';
import { AccessLayout } from '../../components/access-layout';
import { IdentityForm } from '../../components/identity-form';
import { readSession } from '../../lib/session';

export default async function Login() {
  if (await readSession()) redirect('/workspace');
  return <AccessLayout title="Sign in" description="Access your organization’s private workspace.">
    <IdentityForm mode="login" />
    <p className="ir-help">New to Invisible Revenue? <Link href="/register">Create an account</Link>.</p>
  </AccessLayout>;
}
