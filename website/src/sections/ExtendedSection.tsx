import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

export function ExtendedSection() {
  const [opt, setOpt] = useState<'O0' | 'O2'>('O0');
  const [selectedCollision, setSelectedCollision] = useState('E13');
  const { summary, strictUnseenFamily, collisions } = projectData.extended;

  const rows = strictUnseenFamily.filter((r) => r.opt_level === opt);
  const colItem = collisions.find((c) => c.id === selectedCollision) ?? collisions[0];

  return (
    <section
      id="extended"
      className="band"
      style={{ borderTop: '1px dashed var(--tech-line)', background: '#0B0D11' }}
    >
      <div className="container">
        <div
          style={{
            border: '1px dashed var(--tech-line)',
            padding: 'clamp(1.3rem, 3vw, 2.4rem)',
            background: 'rgba(142, 166, 184, 0.025)',
          }}
        >
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '0.65rem', marginBottom: '1rem' }}>
            <span className="tag tag--tech">Supplementary · Isolated from DA1 Primary</span>
            <span className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--muted)' }}>
              experiments/ · {summary.num_programs} programs · {summary.num_families} families · {summary.num_pairs} unordered pairs ({summary.num_positive_pairs} pos / {summary.num_negative_pairs} neg)
            </span>
          </div>

          <SectionHeader
            index="11"
            label="Extended Synthetic Experiment"
            title={<>Two opcode-only <em>blind spots</em> exposed.</>}
            lead="Kept strictly separate from the 8-pair DA1 assignment benchmark. All 24 synthetic C programs were compiled and runtime-verified across 8 operation families, then tested under Strict Unseen-Family 8-Fold Holdout."
          />

          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', marginBottom: '1.25rem' }}>
            <div className="font-mono" style={{ fontSize: '0.72rem', letterSpacing: '0.09em', textTransform: 'uppercase', color: 'var(--muted)' }}>
              Strict Unseen-Family 8-Fold Holdout · 528 test observations
            </div>
            <div className="seg-group">
              <button type="button" className={`seg-btn ${opt === 'O0' ? 'seg-btn--active' : ''}`} onClick={() => setOpt('O0')}>-O0 IR Results</button>
              <button type="button" className={`seg-btn ${opt === 'O2' ? 'seg-btn--active' : ''}`} onClick={() => setOpt('O2')}>-O2 IR Results</button>
            </div>
          </div>

          {/* Blind spot summary */}
          <div className="note-rule note-rule--neg" style={{ marginBottom: '1.5rem' }}>
            {opt === 'O0' ? (
              <>
                <strong>Blind Spot 1 (-O0 icmp predicate blindness):</strong> Linear SVM reaches{' '}
                <strong>Recall = 1.000, Precision = 0.571, F1 = 0.727, AUC = 0.973</strong>. False positives occur because{' '}
                <code>maximum</code> (<code>icmp sgt</code>) and <code>minimum</code> (<code>icmp slt</code>) emit identical opcode histograms.
              </>
            ) : (
              <>
                <strong>Blind Spot 2 (-O2 intrinsic collapse):</strong> Precision drops sharply to{' '}
                <strong>0.308–0.400 (FP = 36–54)</strong> because Clang -O2 lowers <code>max</code>, <code>min</code>, and{' '}
                <code>abs_diff</code> into tiny wrappers calling <code>@llvm.smax</code>, <code>@llvm.smin</code>, and{' '}
                <code>@llvm.abs</code>—all counted identically as <code>call = 2</code>.
              </>
            )}
          </div>

          <div className="data-table-wrap" style={{ marginBottom: '2rem' }}>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Classifier</th>
                  <th className="num">TP</th>
                  <th className="num">TN</th>
                  <th className="num">FP</th>
                  <th className="num">FN</th>
                  <th className="num">Precision</th>
                  <th className="num">Recall</th>
                  <th className="num">F1</th>
                  <th className="num">ROC-AUC</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((r) => (
                  <tr key={r.model}>
                    <td className="primary">{r.model}</td>
                    <td className="num">{r.tp}</td>
                    <td className="num">{r.tn}</td>
                    <td className="num" style={{ color: 'var(--neg)' }}>{r.fp}</td>
                    <td className="num">{r.fn}</td>
                    <td className="num">{r.precision.toFixed(3)}</td>
                    <td className="num">{r.recall.toFixed(3)}</td>
                    <td className="num" style={{ color: r.f1_score >= 0.7 ? 'var(--accent)' : 'var(--text)' }}>{r.f1_score.toFixed(3)}</td>
                    <td className="num">{r.roc_auc !== null ? r.roc_auc.toFixed(3) : '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          {/* Collision Inspector */}
          <div>
            <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '0.75rem', marginBottom: '0.75rem' }}>
              <span className="font-mono" style={{ fontSize: '0.72rem', letterSpacing: '0.09em', textTransform: 'uppercase', color: 'var(--tech)' }}>
                Opcode Collision Inspector · Why max, min &amp; abs_diff Collide
              </span>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem' }}>
                {collisions.map((c) => (
                  <button
                    key={c.id}
                    type="button"
                    onClick={() => setSelectedCollision(c.id)}
                    className="font-mono"
                    style={{
                      background: c.id === selectedCollision ? 'var(--tech-dim)' : 'transparent',
                      border: `1px solid ${c.id === selectedCollision ? 'var(--tech-line)' : 'var(--border)'}`,
                      color: c.id === selectedCollision ? 'var(--tech)' : 'var(--muted)',
                      fontSize: '0.68rem',
                      padding: '0.26rem 0.55rem',
                    }}
                  >
                    {c.id} ({c.family})
                  </button>
                ))}
              </div>
            </div>

            <div className="split-2">
              <div className="data-table-wrap">
                <table className="data-table">
                  <thead>
                    <tr>
                      <th>Program</th>
                      <th>Family</th>
                      <th className="num">icmp</th>
                      <th className="num">br</th>
                      <th className="num">call</th>
                      <th className="num">ret</th>
                      <th className="num">Total</th>
                    </tr>
                  </thead>
                  <tbody>
                    {collisions.map((c) => {
                      const d = opt === 'O0' ? c.o0 : c.o2;
                      const sel = c.id === selectedCollision;
                      return (
                        <tr key={c.id} className={`clickable ${sel ? 'selected' : ''}`} onClick={() => setSelectedCollision(c.id)}>
                          <td className="primary font-mono">{c.id}</td>
                          <td style={{ fontSize: '0.8rem' }}>{c.family}</td>
                          <td className="num">{d.icmp}</td>
                          <td className="num">{d.br}</td>
                          <td className="num" style={{ color: opt === 'O2' ? 'var(--neg)' : undefined }}>{d.call}</td>
                          <td className="num">{d.ret}</td>
                          <td className="num">{d.total}</td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
              <CodeBlock
                code={opt === 'O0' ? colItem.o0.coreIr : colItem.o2.coreIr}
                lang="llvm"
                title={`${colItem.id} · ${colItem.family} (${opt === 'O0' ? '-O0' : '-O2'})`}
                meta={colItem.note}
                maxHeight={260}
              />
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
