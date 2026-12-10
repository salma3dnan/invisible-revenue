import Link from 'next/link';
import { redirect } from 'next/navigation';
import { PageHeader, Shell } from '../../components/archive';
import { UserMenu } from '../../components/identity-form';
import { requireSession } from '../../lib/session';

export default async function Workspace() {
  const session = await requireSession();
  if (!session.organizations.length) redirect('/onboarding');
  if (session.organizations.length === 1) redirect(`/workspace/${session.organizations[0].id}`);
  return <Shell sections={[{ href: '/workspace', label: 'Organizations', current: true }]}>
    <div className="ir-workspace-header"><PageHeader title="Choose an organization" subtitle="Access a workspace in which you have membership." />
      <UserMenu email={session.email} /></div>
    <ul className="fin-record-list">{session.organizations.map((organization) =>
      <li key={organization.id}><Link href={`/workspace/${organization.id}`}>{organization.name}</Link>
        <span>{organization.role}</span></li>)}</ul>
  </Shell>;
}
