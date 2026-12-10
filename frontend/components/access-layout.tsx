import type { ReactNode } from 'react';
import { Breadcrumbs } from './archive';

export function AccessLayout({ title, description, children }: {
  title: string; description: string; children: ReactNode;
}) {
  return <main className="ir-access">
    <header><Breadcrumbs current={title} /></header>
    <div className="ir-access-grid">
      <div className="ir-access-intro"><p>Invisible Revenue</p><h1>{title}</h1><p>{description}</p></div>
      <div className="ir-access-panel">{children}</div>
    </div>
    <footer><a href="/">Back to Invisible Revenue</a> <a href="/design-system">Explore the synthetic component demo</a></footer>
  </main>;
}
