import { redirect } from 'next/navigation';
import { PageHeader, Shell, State } from '../../components/archive';
import { UserMenu } from '../../components/identity-form';
import { requireSession } from '../../lib/session';

export default async function Workspace() {
  const session = await requireSession();
  const organization = session.organizations[0];
  if (!organization) redirect('/onboarding');
  return <Shell sections={[{ href: '/workspace', label: 'Workspace home' }, { href: '#workflows', label: 'Financial workflows' }]}
    note="Financial Intelligence Archive">
    <div className="ir-workspace">
      <div className="ir-workspace-header">
        <PageHeader title={organization.name} subtitle={`Organization workspace · ${organization.role === 'owner' ? 'Owner' : 'Member'}`} />
        <UserMenu email={session.email} />
      </div>
      <section aria-labelledby="records"><h2 id="records">Organization records</h2>
        <State kind="empty"><strong>Your workspace is ready</strong><p>Financial records will be available when import and investigation workflows open.</p></State>
      </section>
      <section id="workflows" aria-labelledby="workflow-heading"><h2 id="workflow-heading">Financial workflows</h2>
        <dl className="ir-workflow-list">
          {['Financial overview', 'Findings and Revenue Evidence Dossier', 'Investigations and recovery',
            'Customers and contracts', 'Data imports and detection rules'].map((name) =>
            <div key={name}><dt>{name}</dt><dd>Unavailable · Phase 7</dd></div>)}
        </dl>
      </section>
    </div>
  </Shell>;
}
