import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';

type Protocol = 'loocv' | 'disjoint' | 'ablation' | 'all28';

function shortModel(name: string) {
  return name.replace('Logistic Regression', 'Log. Reg.').replace('Gradient Boosting', 'Grad. Boost').replace('Decision Tree', 'Dec. Tree').replace('Random Forest', 'Rand. Forest');
}

export function MlSection() {
  const [proto, setProto] = useState<Protocol>('disjoint');
  const [showNote, setShowNote] = useState(false);

  const { loocv, programDisjoint, programDisjointFolds, ablation, all28Diagnostic, featureImportances } = projectData.ml;

  const activeRows =
    proto === 'loocv' ? loocv : proto === 'disjoint' ? programDisjoint : proto === 'all28' ? all28Diagnostic : loocv;

  const disjointErrors = programDisjointFolds.filter((r) => r.correct === 0);

  const rfImp = featureImportances
    .filter((r) => r.model === 'Random Forest')
    .sort((a, b) => b.value - a.value);
  const lrImp = featureImportances
    .filter((r) => r.model === 'Logistic Regression')
    .sort((a, b) => b.abs_value - a.abs_value);

  return (
    <section id="ml" className="band">
      <div className="container">
        <SectionHeader
          index="09"
          label="Machine Learning Evaluation"
          title={<>Seven classifiers, <em>honestly</em> stress-tested.</>}
          lead="All seven models run inside sklearn Pipelines with StandardScaler fit strictly per training fold. Because N = 8 pairs is small, we report Wilson 95% confidence intervals alongside Program-Disjoint 4-Fold Holdout and feature ablation—never cherry-picked accuracy."
        />

        {/* Exploratory caveat banner */}
        <div className="note-rule note-rule--neg" style={{ marginBottom: '2rem' }}>
          <strong>Small-Sample Caveat (N = 8 primary pairs):</strong> One single misclassified pair shifts accuracy by{' '}
          <strong>±12.5%</strong>. Even 8/8 (1.000) carries a wide <strong>Wilson 95% CI of [0.68, 1.00]</strong>. Primary
          LOOCV scores demonstrate clean separability on the DA1 operations—<em>not</em> production-grade generalization.
        </div>

        {/* Protocol tabs */}
        <div className="tab-bar" role="tablist" aria-label="Evaluation protocols" style={{ marginBottom: '1.75rem' }}>
          {[
            ['loocv', 'LOOCV (N=8)'],
            ['disjoint', 'Program-Disjoint 4-Fold'],
            ['ablation', 'Feature Ablation'],
            ['all28', 'All-28 Consistency Check'],
          ].map(([id, lbl]) => (
            <button
              key={id}
              type="button"
              role="tab"
              aria-selected={proto === id}
              className={`tab-btn ${proto === id ? 'tab-btn--active' : ''}`}
              onClick={() => setProto(id as Protocol)}
            >
              {lbl}
            </button>
          ))}
        </div>

        {proto !== 'ablation' ? (
          <div className="split-asymmetric" style={{ gridTemplateColumns: 'minmax(0, 7fr) minmax(0, 5fr)', gap: '1.75rem', marginBottom: '2.5rem' }}>
            {/* Accuracy + Wilson 95% CI whisker plot */}
            <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.25rem' }}>
              <div className="font-mono" style={{ fontSize: '0.69rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.75rem' }}>
                Accuracy with Wilson 95% Confidence Intervals · {proto === 'loocv' ? 'LOOCV (8 folds)' : proto === 'disjoint' ? 'Program-Disjoint (12 test obs)' : 'All-28 Pairs LOOCV (4 pos / 24 neg)'}
              </div>
              <svg viewBox="0 0 600 265" width="100%" role="img" aria-label="Classifier accuracy with Wilson 95 percent confidence intervals">
                {[0.2, 0.4, 0.6, 0.8, 1.0].map((t) => {
                  const x = 112 + (t - 0.2) * (445 / 0.8);
                  return (
                    <g key={t}>
                      <line x1={x} y1={24} x2={x} y2={224} stroke="rgba(255,255,255,0.08)" strokeDasharray={t === 0.5 || t === 1 ? undefined : '2 4'} />
                      <text x={x} y={242} textAnchor="middle" fill="#696E77" fontFamily="IBM Plex Mono" fontSize="9.5">{t.toFixed(1)}</text>
                    </g>
                  );
                })}
                {activeRows.map((r, i) => {
                  const y = 40 + i * 28;
                  const xOf = (v: number) => 112 + (Math.max(0.2, Math.min(1, v)) - 0.2) * (445 / 0.8);
                  return (
                    <g key={r.model}>
                      <text x={102} y={y + 4} textAnchor="end" fill="#F1EFE9" fontFamily="IBM Plex Mono" fontSize="10.2">{shortModel(r.model)}</text>
                      <line x1={xOf(r.acc_ci95_low)} y1={y} x2={xOf(r.acc_ci95_high)} y2={y} stroke="#8EA6B8" strokeWidth="2.2" />
                      <line x1={xOf(r.acc_ci95_low)} y1={y - 5} x2={xOf(r.acc_ci95_low)} y2={y + 5} stroke="#8EA6B8" strokeWidth="1.4" />
                      <line x1={xOf(r.acc_ci95_high)} y1={y - 5} x2={xOf(r.acc_ci95_high)} y2={y + 5} stroke="#8EA6B8" strokeWidth="1.4" />
                      <circle cx={xOf(r.accuracy)} cy={y} r={5.4} fill={r.accuracy === 1 ? '#D6A96C' : r.accuracy >= 0.8 ? '#8EA6B8' : '#C97A7E'} />
                      <text x={566} y={y + 4} textAnchor="start" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="9.8">{r.accuracy.toFixed(3)}</text>
                    </g>
                  );
                })}
              </svg>
              <div className="font-mono" style={{ fontSize: '0.67rem', color: 'var(--muted)', marginTop: '0.5rem' }}>
                Horizontal whiskers depict exact two-sided Wilson score 95% confidence intervals.
              </div>
            </div>

            {/* Compact Confusion Matrix grid */}
            <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.25rem' }}>
              <div className="font-mono" style={{ fontSize: '0.69rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.85rem' }}>
                Confusion Matrices (TN · FP / FN · TP)
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(126px, 1fr))', gap: '0.7rem' }}>
                {activeRows.map((r) => (
                  <div key={r.model} style={{ border: '1px solid var(--border)', padding: '0.5rem', background: 'var(--bg)' }}>
                    <div className="font-mono" style={{ fontSize: '0.66rem', color: 'var(--text)', marginBottom: '0.35rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                      {shortModel(r.model)}
                    </div>
                    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 2, fontFamily: 'var(--font-mono)', fontSize: '0.78rem', textAlign: 'center' }}>
                      <div style={{ padding: '0.28rem', background: 'rgba(142,166,184,0.18)', color: 'var(--text)' }} title="True Negatives">{r.tn}</div>
                      <div style={{ padding: '0.28rem', background: r.fp > 0 ? 'rgba(201,122,126,0.28)' : 'rgba(255,255,255,0.03)', color: r.fp > 0 ? 'var(--neg)' : 'var(--muted)' }} title="False Positives">{r.fp}</div>
                      <div style={{ padding: '0.28rem', background: r.fn > 0 ? 'rgba(201,122,126,0.28)' : 'rgba(255,255,255,0.03)', color: r.fn > 0 ? 'var(--neg)' : 'var(--muted)' }} title="False Negatives">{r.fn}</div>
                      <div style={{ padding: '0.28rem', background: 'rgba(214,169,108,0.22)', color: 'var(--accent)' }} title="True Positives">{r.tp}</div>
                    </div>
                  </div>
                ))}
              </div>
              <div className="font-mono" style={{ fontSize: '0.66rem', color: 'var(--muted)', marginTop: '0.8rem' }}>
                Metrics table below shows exact Precision, Recall, F1, Specificity &amp; ROC-AUC.
              </div>
            </div>
          </div>
        ) : (
          /* Feature-View Ablation Chart */
          <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.25rem', marginBottom: '2.5rem' }}>
            <div className="font-mono" style={{ fontSize: '0.69rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.9rem' }}>
              Feature-View Ablation Study (LOOCV F1-Score) · Instruction-Only vs. CFG-Only vs. Hybrid
            </div>
            <svg viewBox="0 0 740 280" width="100%" role="img" aria-label="Feature ablation F1 score comparison">
              {[0, 0.25, 0.5, 0.75, 1.0].map((t) => {
                const y = 215 - t * 175;
                return (
                  <g key={t}>
                    <line x1={48} y1={y} x2={720} y2={y} stroke="rgba(255,255,255,0.08)" strokeDasharray={t === 0.5 ? '3 4' : undefined} />
                    <text x={40} y={y + 4} textAnchor="end" fill="#696E77" fontFamily="IBM Plex Mono" fontSize="9.5">{t.toFixed(2)}</text>
                  </g>
                );
              })}
              {loocv.map((m, idx) => {
                const gx = 70 + idx * 93;
                const views: [string, string][] = [
                  ['instruction_only', '#8EA6B8'],
                  ['cfg_only', '#C97A7E'],
                  ['hybrid', '#D6A96C'],
                ];
                return (
                  <g key={m.model}>
                    {views.map(([v, col], vi) => {
                      const row = ablation.find((r) => r.feature_view === v && r.model === m.model);
                      const val = row?.f1_score ?? 0;
                      const h = val * 175;
                      return (
                        <g key={v}>
                          <rect x={gx + vi * 20} y={215 - h} width={16} height={h} fill={col} opacity={0.9} />
                          <text x={gx + vi * 20 + 8} y={210 - h} textAnchor="middle" fill={col} fontFamily="IBM Plex Mono" fontSize="7.8">
                            {val.toFixed(2)}
                          </text>
                        </g>
                      );
                    })}
                    <text x={gx + 26} y={236} textAnchor="middle" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="9.2">
                      {shortModel(m.model)}
                    </text>
                  </g>
                );
              })}
            </svg>
            <div className="font-mono" style={{ display: 'flex', flexWrap: 'wrap', gap: '1.25rem', fontSize: '0.68rem', color: 'var(--text-2)', marginTop: '0.4rem' }}>
              <span><span style={{ display: 'inline-block', width: 9, height: 9, background: '#8EA6B8', marginRight: 6 }} />Instruction-Only (8 feats)</span>
              <span><span style={{ display: 'inline-block', width: 9, height: 9, background: '#C97A7E', marginRight: 6 }} />CFG-Only (8 feats)</span>
              <span><span style={{ display: 'inline-block', width: 9, height: 9, background: '#D6A96C', marginRight: 6 }} />Hybrid (10 feats)</span>
            </div>
          </div>
        )}

        {/* Exact Disjoint Root-Cause Callout */}
        {proto === 'disjoint' && (
          <div className="note-rule" style={{ marginBottom: '2rem' }}>
            <strong>Root-Cause Diagnosis ({disjointErrors.length} fold errors across all 7 models):</strong> Holding out{' '}
            <code>Addition (P1, P2)</code> removes the <em>only</em> arithmetic-vs-arithmetic negative pairs from training,
            leaving 3 clones and just 2 branching-vs-arithmetic negatives (<code>P3–P7</code>, <code>P5–P8</code>). Every
            model took the shortcut <em>“identical CFG ⇒ clone”</em> and falsely flagged <code>P1–P3</code> and{' '}
            <code>P1–P5</code>. Crucially, <strong>Logistic Regression and Linear SVM kept ROC-AUC = 1.000</strong>—their
            ranking remained perfect while only the 0.5 threshold shifted.
          </div>
        )}

        {/* Detailed metrics table */}
        <div className="data-table-wrap" style={{ marginBottom: '2.5rem' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Classifier</th>
                <th className="num">TP</th>
                <th className="num">TN</th>
                <th className="num">FP</th>
                <th className="num">FN</th>
                <th className="num">Accuracy</th>
                <th className="num">95% Wilson CI</th>
                <th className="num">Precision</th>
                <th className="num">Recall</th>
                <th className="num">F1</th>
                <th className="num">ROC-AUC</th>
              </tr>
            </thead>
            <tbody>
              {activeRows.map((r) => (
                <tr key={r.model}>
                  <td className="primary">{r.model}</td>
                  <td className="num">{r.tp}</td>
                  <td className="num">{r.tn}</td>
                  <td className="num" style={{ color: r.fp > 0 ? 'var(--neg)' : undefined }}>{r.fp}</td>
                  <td className="num">{r.fn}</td>
                  <td className="num" style={{ color: r.accuracy === 1 ? 'var(--accent)' : 'var(--text)' }}>{r.accuracy.toFixed(3)}</td>
                  <td className="num" style={{ color: 'var(--muted)' }}>[{r.acc_ci95_low.toFixed(2)}, {r.acc_ci95_high.toFixed(2)}]</td>
                  <td className="num">{r.precision.toFixed(3)}</td>
                  <td className="num">{r.recall.toFixed(3)}</td>
                  <td className="num">{r.f1_score.toFixed(3)}</td>
                  <td className="num">{r.roc_auc !== null ? r.roc_auc.toFixed(3) : '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Exploratory Feature Importance (RF vs LR) */}
        <div className="split-2">
          <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.2rem' }}>
            <div className="font-mono" style={{ fontSize: '0.68rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.8rem' }}>
              Random Forest Gini Importance (Exploratory · N=8)
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
              {rfImp.map((row) => (
                <div key={row.feature} style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1.3fr) minmax(0, 1fr) 44px', gap: '0.6rem', alignItems: 'center' }}>
                  <span className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--text-2)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{row.feature}</span>
                  <div style={{ height: 8, background: 'rgba(255,255,255,0.05)' }}>
                    <div style={{ width: `${(row.value / (rfImp[0]?.value || 1)) * 100}%`, height: '100%', background: 'var(--tech)' }} />
                  </div>
                  <span className="font-mono" style={{ fontSize: '0.68rem', textAlign: 'right', color: 'var(--text)' }}>{row.value.toFixed(3)}</span>
                </div>
              ))}
            </div>
          </div>

          <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.2rem' }}>
            <div className="font-mono" style={{ fontSize: '0.68rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.8rem' }}>
              Logistic Regression Standardized Weights (N=8)
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.45rem' }}>
              {lrImp.map((row) => {
                const maxAbs = lrImp[0]?.abs_value || 1;
                const pct = (Math.abs(row.value) / maxAbs) * 50;
                const pos = row.value >= 0;
                return (
                  <div key={row.feature} style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1.3fr) minmax(0, 1fr) 50px', gap: '0.6rem', alignItems: 'center' }}>
                    <span className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--text-2)', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{row.feature}</span>
                    <div style={{ height: 8, background: 'rgba(255,255,255,0.05)', position: 'relative' }}>
                      <div style={{ position: 'absolute', left: '50%', top: -1, bottom: -1, width: 1, background: 'var(--border-strong)' }} />
                      <div
                        style={{
                          position: 'absolute',
                          top: 0,
                          bottom: 0,
                          left: pos ? '50%' : `${50 - pct}%`,
                          width: `${pct}%`,
                          background: pos ? 'var(--accent)' : 'var(--neg)',
                        }}
                      />
                    </div>
                    <span className="font-mono" style={{ fontSize: '0.68rem', textAlign: 'right', color: pos ? 'var(--accent)' : 'var(--neg)' }}>
                      {row.value >= 0 ? '+' : ''}{row.value.toFixed(3)}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        </div>

        {/* Expandable methodology note */}
        <div style={{ marginTop: '1.25rem' }}>
          <button
            type="button"
            onClick={() => setShowNote((v) => !v)}
            className="font-mono"
            style={{ background: 'transparent', border: '1px solid var(--border)', color: 'var(--muted)', fontSize: '0.69rem', padding: '0.38rem 0.78rem', letterSpacing: '0.07em', textTransform: 'uppercase' }}
          >
            {showNote ? 'Hide' : 'Read'} Leakage-Prevention &amp; Pipeline Notes
          </button>
          {showNote && (
            <p className="prose-p" style={{ marginTop: '0.75rem', fontSize: '0.88rem', maxWidth: '80ch' }}>
              {projectData.ml.methodologicalNote} In addition, <code>train_model.py</code> programmatically asserts zero
              shared program IDs between every training and test fold in the 4-fold Program-Disjoint protocol.
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
