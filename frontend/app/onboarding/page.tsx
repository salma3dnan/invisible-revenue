import { redirect } from 'next/navigation';
import { AccessLayout } from '../../components/access-layout';
import { IdentityForm, UserMenu } from '../../components/identity-form';
import { requireSession } from '../../lib/session';

export default async function Onboarding() {
  const session = await requireSession();
  if (session.organizations.length) redirect('/workspace');
  return <AccessLayout title="Set up your organization" description="Create a workspace for your organization. Your account will be its owner.">
    <IdentityForm mode="organizations" />
    <UserMenu email={session.email} />
  </AccessLayout>;
}
