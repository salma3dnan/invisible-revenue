import { State } from '../../components/archive';

export default function LoadingWorkspace() {
  return <main className="ir-access"><h1>Workspace</h1><State kind="loading">Verifying access…</State></main>;
}
