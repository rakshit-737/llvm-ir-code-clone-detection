import { projectData } from '../data';

export function GlanceStrip() {
  const { meta, parserValidation, extended } = projectData;
  const totalVerified = parserValidation.o0.num_files + parserValidation.o2.num_files;
  const totalOpcodes = meta.coreInstructions.length + meta.extendedInstructions.length;

  const primaryStats = [
    { val: String(projectData.programs.length), label: 'Primary C Programs', sub: 'P1–P8 (Type-1, 2, 3)' },
    { val: String(projectData.pairs.o0.length), label: 'Labelled DA1 Pairs', sub: '4 clones · 4 non-clones' },
    { val: String(totalOpcodes), label: 'LLVM Opcode Features', sub: '10 core + 17 extended' },
    { val: String(projectData.ml.loocv.length), label: 'ML Classifiers', sub: 'Inside sklearn Pipelines' },
    { val: `${totalVerified}`, label: 'Verified IR Modules', sub: '8 -O0 + 8 -O2 (0 errors)' },
    { val: String(meta.randomSeed), label: 'Random Seed', sub: 'SHA-256 deterministic' },
  ];

  const extStats = [
    { val: String(extended.summary.num_programs), label: 'Synthetic Programs', sub: `${extended.summary.num_families} operation families` },
    { val: String(extended.summary.num_pairs), label: 'Unordered Pairs', sub: '24 clones · 252 non-clones' },
  ];

  return (
    <section
      aria-label="Project at a glance"
      style={{
        borderTop: '1px solid var(--border)',
        borderBottom: '1px solid var(--border)',
        background: 'var(--bg-2)',
      }}
    >
      <div className="container" style={{ paddingBlock: '1.7rem' }}>
        <div className="glance-grid">
          <div className="glance-group">
            <div className="eyebrow" style={{ marginBottom: '0.85rem', fontSize: '0.64rem' }}>
              Primary DA1 Benchmark
            </div>
            <div className="glance-row glance-row--6">
              {primaryStats.map((s) => (
                <div key={s.label} className="glance-cell">
                  <div className="glance-val">{s.val}</div>
                  <div className="glance-lbl">{s.label}</div>
                  <div className="glance-sub">{s.sub}</div>
                </div>
              ))}
            </div>
          </div>

          <div className="glance-group glance-group--sep">
            <div className="eyebrow eyebrow--tech" style={{ marginBottom: '0.85rem', fontSize: '0.64rem' }}>
              Supplementary Synthetic (Isolated)
            </div>
            <div className="glance-row glance-row--2">
              {extStats.map((s) => (
                <div key={s.label} className="glance-cell">
                  <div className="glance-val" style={{ color: 'var(--tech)' }}>{s.val}</div>
                  <div className="glance-lbl">{s.label}</div>
                  <div className="glance-sub">{s.sub}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>

      <style>{`
        .glance-grid {
          display: grid;
          grid-template-columns: minmax(0, 3.1fr) minmax(0, 1fr);
          gap: 1.75rem;
        }
        .glance-group--sep {
          border-left: 1px dashed var(--border-strong);
          padding-left: 1.75rem;
        }
        .glance-row--6 {
          display: grid;
          grid-template-columns: repeat(6, minmax(0, 1fr));
          gap: 1rem;
        }
        .glance-row--2 {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 1rem;
        }
        .glance-val {
          font-family: var(--font-display);
          font-size: clamp(1.9rem, 2.8vw, 2.5rem);
          line-height: 1;
          color: var(--text);
          font-variant-numeric: tabular-nums;
          margin-bottom: 0.35rem;
        }
        .glance-lbl {
          font-size: 0.78rem;
          font-weight: 500;
          color: var(--text);
          line-height: 1.25;
        }
        .glance-sub {
          font-family: var(--font-mono);
          font-size: 0.64rem;
          color: var(--muted);
          margin-top: 0.18rem;
          line-height: 1.3;
        }
        @media (max-width: 1080px) {
          .glance-grid { grid-template-columns: minmax(0, 1fr); }
          .glance-group--sep {
            border-left: none;
            border-top: 1px dashed var(--border-strong);
            padding-left: 0;
            padding-top: 1.3rem;
          }
          .glance-row--6 { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        }
        @media (max-width: 560px) {
          .glance-row--6 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
      `}</style>
    </section>
  );
}
