import { ArrowUpRight, FileText, Github } from 'lucide-react';
import { projectData, REPO_BLOB, REPO_URL, REPORT_URL } from '../data';
import { SectionHeader } from '../components/SectionHeader';

const RESOURCES: [string, string, string][] = [
  ['Full Project Report (PDF)', '26-page submission report with all tables & figures', REPORT_URL],
  ['GitHub Repository', 'Complete source code, IR files, CSVs & 196 commits', REPO_URL],
  ['README Documentation', 'Quickstart, architecture summary & key findings', `${REPO_BLOB}/README.md`],
  ['Verification & QA Report', 'Parser checks, SHA-256 determinism & defect log', `${REPO_BLOB}/results/VERIFICATION_REPORT.md`],
  ['main.py', 'End-to-end single-command pipeline orchestrator', `${REPO_BLOB}/main.py`],
  ['ir_parser.py', 'Dual llvmlite + grammar-aware textual parser', `${REPO_BLOB}/ir_parser.py`],
  ['cfg_features.py', 'NetworkX CFG builder & invariant verification', `${REPO_BLOB}/cfg_features.py`],
  ['train_model.py', '7 classifiers, LOOCV, disjoint CV & ablation', `${REPO_BLOB}/train_model.py`],
  ['visualize_results.py', 'Publication-quality 300-DPI Matplotlib suite', `${REPO_BLOB}/visualize_results.py`],
];

export function CreditsFooter() {
  const { meta } = projectData;
  return (
    <>
      <section id="resources" className="band band--alt">
        <div className="container">
          <SectionHeader
            index="14"
            label="Project Report & Source Code"
            title={<>Read the paper, <em>inspect</em> the code.</>}
          />

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(290px, 1fr))', gap: '0', borderTop: '1px solid var(--border)', borderLeft: '1px solid var(--border)' }}>
            {RESOURCES.map(([title, desc, href], i) => (
              <a
                key={title}
                href={href}
                target="_blank"
                rel="noreferrer"
                style={{
                  padding: '1.15rem 1.25rem',
                  borderRight: '1px solid var(--border)',
                  borderBottom: '1px solid var(--border)',
                  background: i === 0 ? 'rgba(214,169,108,0.06)' : 'transparent',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  gap: '0.5rem',
                  transition: 'background 150ms',
                }}
                onMouseEnter={(e) => (e.currentTarget.style.background = i === 0 ? 'rgba(214,169,108,0.11)' : 'rgba(255,255,255,0.025)')}
                onMouseLeave={(e) => (e.currentTarget.style.background = i === 0 ? 'rgba(214,169,108,0.06)' : 'transparent')}
              >
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem' }}>
                  <span style={{ fontWeight: 500, fontSize: '0.94rem', color: i === 0 ? 'var(--accent)' : 'var(--text)', display: 'inline-flex', alignItems: 'center', gap: '0.45rem' }}>
                    {i === 0 ? <FileText size={15} /> : i === 1 ? <Github size={15} /> : null}
                    {title}
                  </span>
                  <ArrowUpRight size={14} style={{ color: 'var(--muted)', flexShrink: 0 }} />
                </div>
                <span style={{ fontSize: '0.82rem', color: 'var(--text-2)', lineHeight: 1.5 }}>{desc}</span>
              </a>
            ))}
          </div>
        </div>
      </section>

      {/* Editorial Colophon / Author Credits */}
      <footer style={{ borderTop: '1px solid var(--border-strong)', background: 'var(--bg)', paddingBlock: '3.5rem 2.75rem' }}>
        <div className="container">
          <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'flex-end', gap: '2rem', paddingBottom: '2rem', borderBottom: '1px solid var(--border-subtle)' }}>
            <div>
              <div className="eyebrow" style={{ marginBottom: '0.65rem' }}>Author &amp; Academic Colophon</div>
              <div className="font-display" style={{ fontSize: 'clamp(1.8rem, 3.2vw, 2.5rem)', color: 'var(--text)', lineHeight: 1.1 }}>
                {meta.author}
              </div>
              <div className="font-mono" style={{ fontSize: '0.78rem', color: 'var(--text-2)', marginTop: '0.45rem', lineHeight: 1.65 }}>
                {meta.regNo} · {meta.institution}
                <br />
                {meta.course} · {meta.assignment}
              </div>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.85rem' }}>
              <a href="https://github.com/rakshit-737" target="_blank" rel="noreferrer" className="btn btn--ghost">
                github.com/rakshit-737 <ArrowUpRight size={13} />
              </a>
              <a href={REPO_URL} target="_blank" rel="noreferrer" className="btn btn--primary">
                Project Repository <ArrowUpRight size={13} />
              </a>
            </div>
          </div>

          <div
            className="font-mono"
            style={{
              display: 'flex',
              flexWrap: 'wrap',
              justifyContent: 'space-between',
              gap: '0.75rem',
              paddingTop: '1.25rem',
              fontSize: '0.68rem',
              color: 'var(--muted)',
              letterSpacing: '0.06em',
            }}
          >
            <span>LLVM {meta.llvmliteVersion} · {meta.clangVersion} · Python {meta.pythonVersion}</span>
            <span>All displayed metrics loaded directly from repository artifacts (seed = {meta.randomSeed}).</span>
          </div>
        </div>
      </footer>
    </>
  );
}
