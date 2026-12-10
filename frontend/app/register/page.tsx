import Link from 'next/link';
import { redirect } from 'next/navigation';
import { AccessLayout } from '../../components/access-layout';
import { IdentityForm } from '../../components/identity-form';
import { readSession } from '../../lib/session';

export default async function Register() {
  if (await readSession()) redirect('/workspace');
  return <AccessLayout title="Create your account" description="Set up sign-in credentials for your workspace.">
    <IdentityForm mode="register" />
    <p className="ir-help">Already registered? <Link href="/login">Sign in</Link>.</p>
  </AccessLayout>;
}
