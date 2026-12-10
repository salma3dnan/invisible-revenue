import Link from 'next/link';

const categories = [
  ['Unbilled services', 'Compare completed delivery with invoice records and agreed billing dates.'],
  ['Contract underbilling', 'Compare contractual obligations with valid invoicing and approved adjustments.'],
  ['Unauthorized discounts', 'Check applied discounts against documented approvals and policy limits.'],
  ['Payment reconciliation', 'Trace receipts and allocations, keeping unallocated cash distinct from revenue exposure.'],
];

export default function HomePage() {
  return <main className="ir-public">
    <header className="ir-public-nav">
      <Link href="/" className="ds-brand" aria-label="Invisible Revenue home">Invisible Revenue<span>.</span></Link>
      <nav aria-label="Public navigation"><a href="#investigations">Investigations</a><a href="#method">Method</a><Link href="/login">Sign in</Link></nav>
    </header>
    <section className="ir-hero" aria-labelledby="intro-title">
      <div>
        <p className="ir-kicker">Financial Intelligence Archive</p>
        <h1 id="intro-title">Find what the ledger <em>cannot explain.</em></h1>
        <p className="ir-lead">A completed service can go unbilled. A receipt can arrive without an allocation. Invisible Revenue connects the records that tell you where to look.</p>
        <div className="ir-actions"><Link className="ds-button" data-variant="primary" href="/workspace">Open workspace</Link>
          <Link className="ds-button" href="/design-system">Explore the synthetic demo</Link></div>
      </div>
      <aside className="ir-hero-evidence" aria-labelledby="evidence-heading">
        <p className="ir-kicker">Investigation evidence</p>
        <h2 id="evidence-heading">Follow the record.</h2>
        <dl>
          <div><dt>Agreement</dt><dd>What was owed</dd></div>
          <div><dt>Delivery</dt><dd>What was completed</dd></div>
          <div><dt>Invoice</dt><dd>What was billed</dd></div>
          <div><dt>Receipt</dt><dd>What was collected</dd></div>
        </dl>
      </aside>
    </section>
    <section id="investigations" className="ir-public-section">
      <h2>Four ways to examine the gap</h2>
      <dl className="ir-categories">{categories.map(([label, description]) =>
        <div key={label}><dt>{label}</dt><dd>{description}</dd></div>
      )}</dl>
    </section>
    <section id="method" className="ir-public-section ir-method">
      <div><h2>From discrepancy to evidence</h2>
      <p>Compare the expected amount with the recorded amount. Review the rule, calculation and source documents before drawing a conclusion.</p></div>
      <div><h3>Revenue Evidence Dossier</h3>
      <p>The planned dossier will bring the calculation, linked records and investigation decisions into one view.</p></div>
    </section>
    <p className="foundation-state" role="status">This release provides account and workspace setup. The component demo uses synthetic records.</p>
    <footer className="archive-footer"><span>Invisible Revenue</span><Link href="/design-system">Design system and synthetic demo</Link></footer>
  </main>;
}
