import { notFound } from 'next/navigation';
import { PageHeader, Shell } from '../../../../components/archive';
import { MutationFeedback } from '../../../../components/financial-forms';
import { UserMenu } from '../../../../components/identity-form';
import { EvidenceDossier, Executive, Findings, Imports, Records, RecoveryRegister, Runs, type Params } from '../../../../components/financial-views';
import { Audit, Reporting } from '../../../../components/reporting-views';
import { requireSession } from '../../../../lib/session';

const navigation = [
  { slug: '', name: 'Executive overview' }, { slug: 'findings', name: 'Findings register' },
  { slug: 'recovery', name: 'Recovery' }, { slug: 'records', name: 'Financial records' },
  { slug: 'imports', name: 'Data imports' }, { slug: 'detection', name: 'Detection rules' },
  { slug: 'reports', name: 'Reports' }, { slug: 'audit', name: 'Audit history' },
] as const;

export default async function WorkspacePage({ params, searchParams }: {
  params: Promise<{ org: string; screen?: string[] }>; searchParams: Promise<Params>;
}) {
  const session = await requireSession();
  const { org, screen = [] } = await params;
  const query = await searchParams;
  const organization = session.organizations.find((candidate) => String(candidate.id) === org);
  if (!organization) notFound();
  const slug = screen[0] ?? '';
  const entry = navigation.find((item) => item.slug === slug);
  const findingId = slug === 'findings' && /^[a-f0-9]{64}$/.test(screen[1] ?? '') ? screen[1] : undefined;
  const reportId = slug === 'reports' && /^[a-f0-9]{32}$/.test(screen[1] ?? '') ? screen[1] : undefined;
  if (!entry || screen.length > 2 || (screen.length === 2 && !findingId && !reportId)) notFound();
  const root = `/workspace/${org}`;
  const props = { org: organization.id, owner: organization.role === 'owner', query };
  const views = { '': Executive, findings: Findings, recovery: RecoveryRegister, records: Records, imports: Imports, detection: Runs, reports: Reporting, audit: Audit };
  const View = views[entry.slug];
  const sections = navigation.map((destination) => ({
    href: destination.slug ? `${root}/${destination.slug}` : root,
    label: destination.name, current: destination.slug === slug,
  }));
  return <Shell sections={sections} note={organization.name}>
    <div className="ir-workspace-header">
      <PageHeader title={findingId ? 'Revenue Evidence Dossier' : entry.name}
        subtitle={`${organization.name} · ${props.owner ? 'Owner' : 'Member'}`} />
      <UserMenu email={session.email} />
    </div>
    {session.organizations.length > 1 && <p className="fin-help"><a href="/workspace">Switch organization</a></p>}
    <MutationFeedback />
    {findingId ? <EvidenceDossier {...props} findingId={findingId} /> : <View {...props} reportId={reportId} />}
  </Shell>;
}
