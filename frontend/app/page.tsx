/** Foundation-only editorial shell. No fabricated findings, metrics or product claims. */
export default function HomePage() {
  return (
    <main className="archive-shell">
      <header className="archive-header">
        <a className="wordmark" href="/" aria-label="Invisible Revenue home">INVISIBLE<span>REVENUE</span><span className="wordmark-dot">.</span></a>
        <span className="archive-header-note">Financial Intelligence Archive / Foundation</span>
      </header>
      <section className="archive-intro" aria-labelledby="intro-title">
        <p className="eyebrow">REVENUE ASSURANCE / SYSTEM RECORD 001</p>
        <h1 id="intro-title">Find what the ledger <em>cannot explain.</em></h1>
        <p className="intro-copy">An evidence-led platform for examining the distance between contractual revenue, invoicing and collections.</p>
        <div className="foundation-state" role="status">
          <span className="status-symbol" aria-hidden="true" />
          Technical foundation in progress — no financial findings have been generated.
        </div>
      </section>
      <footer className="archive-footer">
        <span>INVESTIGATE / EXPLAIN / VERIFY</span>
        <span>Illustrative project · Synthetic data only</span>
      </footer>
    </main>
  );
}
