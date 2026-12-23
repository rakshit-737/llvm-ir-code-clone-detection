import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';

const VIEWS = [
  ['Instruction Features', '27 LLVM opcode counts (10 core + 17 extended), total/unique counts, and normalized frequencies (count / total).'],
  ['CFG Structural Features', '16 graph-theoretic metrics extracted via NetworkX: basic blocks, edges, branches, density, degrees, and cyclomatic complexity.'],
  ['Hybrid Representation', 'One-to-one validated merge (8 × 66) adding arithmetic, memory, and control-flow ratios. Scaling happens strictly inside CV folds.'],
];

export function FeatureSection() {
  const [progId, setProgId] = useState('P7');
  const [opt, setOpt] = useState<'o0' | 'o2'>('o0');
  const [showAllOps, setShowAllOps] = useState(false);

  const instRow = (opt === 'o0' ? projectData.features.instructionO0 : projectData.features.instructionO2).find((r) => r.program_id === progId)!;
  const cfgRow = (opt === 'o0' ? projectData.features.cfgO0 : projectData.features.cfgO2).find((r) => r.program_id === progId)!;
  const coreOps = projectData.meta.coreInstructions;
  const extOps = projectData.meta.extendedInstructions;
  const maxCore = Math.max(1, ...coreOps.map((op) => Number(instRow[op] ?? 0)));

  return (
    <section id="features" className="band band--alt">
      <div className="container">
        <SectionHeader
          index="06"
          label="Feature Engineering"
          title={<>Three views of a <em>compiled</em> program.</>}
          lead="Explore the actual extracted feature vector for every benchmark program. Core opcodes are scaled relative to the program’s own peak count; extended opcodes are shown transparently even when zero."
        />

        {/* Three feature views strip */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(250px, 1fr))', gap: '1.5rem', marginBottom: '2.5rem' }}>
          {VIEWS.map(([title, desc], i) => (
            <div key={title} style={{ borderTop: `2px solid ${i === 2 ? 'var(--accent)' : i === 1 ? 'var(--tech)' : 'var(--border-strong)'}`, paddingTop: '0.85rem' }}>
              <div className="font-mono" style={{ fontSize: '0.68rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase' }}>
                View 0{i + 1}
              </div>
              <h3 style={{ margin: '0.3rem 0 0.45rem', fontSize: '1.05rem', fontWeight: 500, color: 'var(--text)' }}>{title}</h3>
              <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--text-2)', lineHeight: 1.6 }}>{desc}</p>
            </div>
          ))}
        </div>

        {/* Interactive Feature Explorer */}
        <div style={{ border: '1px solid var(--border-strong)', background: 'var(--bg)', padding: 'clamp(1.2rem, 2.5vw, 1.8rem)' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', borderBottom: '1px solid var(--border)', paddingBottom: '0.9rem', marginBottom: '1.4rem' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem' }}>
              {projectData.programs.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => setProgId(p.id)}
                  className="font-mono"
                  style={{
                    background: p.id === progId ? 'var(--accent-dim)' : 'transparent',
                    border: `1px solid ${p.id === progId ? 'var(--accent-line)' : 'var(--border)'}`,
                    color: p.id === progId ? 'var(--accent)' : 'var(--text-2)',
                    padding: '0.34rem 0.68rem',
                    fontSize: '0.73rem',
                  }}
                >
                  {p.id}
                </button>
              ))}
            </div>
            <div className="seg-group">
              <button type="button" className={`seg-btn ${opt === 'o0' ? 'seg-btn--active' : ''}`} onClick={() => setOpt('o0')}>-O0 Features</button>
              <button type="button" className={`seg-btn ${opt === 'o2' ? 'seg-btn--active' : ''}`} onClick={() => setOpt('o2')}>-O2 Features</button>
            </div>
          </div>

          <div className="split-asymmetric" style={{ gap: '2rem' }}>
            {/* Core 10 opcode horizontal bars */}
            <div>
              <div className="font-mono" style={{ fontSize: '0.7rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.9rem' }}>
                Core 10 LLVM Opcodes · {progId} ({opt === 'o0' ? '-O0' : '-O2'})
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.58rem' }}>
                {coreOps.map((op) => {
                  const val = Number(instRow[op] ?? 0);
                  const freq = Number(instRow[`freq_${op}`] ?? 0) * 100;
                  const isSem = projectData.meta.semanticInstructions.includes(op);
                  return (
                    <div key={op} style={{ display: 'grid', gridTemplateColumns: '64px minmax(0, 1fr) 82px', alignItems: 'center', gap: '0.75rem' }}>
                      <span className="font-mono" style={{ fontSize: '0.76rem', color: isSem ? 'var(--accent)' : 'var(--text-2)' }}>{op}</span>
                      <div style={{ height: 10, background: 'rgba(255,255,255,0.045)', position: 'relative' }}>
                        <div
                          style={{
                            width: `${(val / maxCore) * 100}%`,
                            height: '100%',
                            background: isSem ? 'var(--accent)' : 'var(--tech)',
                            transition: 'width 260ms var(--ease-out)',
                          }}
                        />
                      </div>
                      <span className="font-mono" style={{ fontSize: '0.71rem', textAlign: 'right', color: val > 0 ? 'var(--text)' : 'var(--muted)' }}>
                        {val} <span style={{ color: 'var(--muted)' }}>({freq.toFixed(1)}%)</span>
                      </span>
                    </div>
                  );
                })}
              </div>
              <div style={{ marginTop: '0.85rem', display: 'flex', gap: '1.25rem', fontFamily: 'var(--font-mono)', fontSize: '0.67rem', color: 'var(--muted)' }}>
                <span><span style={{ display: 'inline-block', width: 8, height: 8, background: 'var(--accent)', marginRight: 6 }} />Semantic opcode</span>
                <span><span style={{ display: 'inline-block', width: 8, height: 8, background: 'var(--tech)', marginRight: 6 }} />Memory / boilerplate</span>
              </div>
            </div>

            {/* CFG metrics + total summary */}
            <div>
              <div className="font-mono" style={{ fontSize: '0.7rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.9rem' }}>
                Module Totals &amp; CFG Structural Vector
              </div>
              <div className="data-table-wrap">
                <table className="data-table">
                  <tbody>
                    {[
                      ['Total instructions', instRow.total_instructions],
                      ['Unique opcodes', instRow.unique_opcodes],
                      ['Defined functions', cfgRow.num_functions],
                      ['Basic blocks (total / core)', `${cfgRow.num_basic_blocks} / ${cfgRow.core_fn_basic_blocks}`],
                      ['CFG edges (total / core)', `${cfgRow.num_cfg_edges} / ${cfgRow.core_fn_cfg_edges}`],
                      ['Conditional / unconditional br', `${cfgRow.num_conditional_branches} / ${cfgRow.num_unconditional_branches}`],
                      ['Avg blocks per function', Number(cfgRow.avg_blocks_per_function).toFixed(2)],
                      ['Intra-procedural CFG density', Number(cfgRow.cfg_density).toFixed(4)],
                      ['Max out-degree / in-degree', `${cfgRow.max_out_degree} / ${cfgRow.max_in_degree}`],
                      ['McCabe complexity (total / core)', `${cfgRow.cyclomatic_complexity} / ${cfgRow.core_fn_cyclomatic}`],
                    ].map(([k, v]) => (
                      <tr key={String(k)}>
                        <td style={{ color: 'var(--text-2)' }}>{k}</td>
                        <td className="num primary">{v}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Toggle full 17 extended opcodes */}
          <div style={{ marginTop: '1.25rem', paddingTop: '1rem', borderTop: '1px solid var(--border-subtle)' }}>
            <button
              type="button"
              onClick={() => setShowAllOps((s) => !s)}
              className="font-mono"
              style={{ background: 'transparent', border: '1px solid var(--border)', color: 'var(--tech)', fontSize: '0.7rem', padding: '0.38rem 0.78rem', letterSpacing: '0.07em', textTransform: 'uppercase' }}
            >
              {showAllOps ? 'Hide' : 'Inspect'} all 17 extended opcodes
            </button>
            {showAllOps && (
              <div style={{ marginTop: '0.9rem', display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(112px, 1fr))', gap: '0.45rem' }}>
                {extOps.map((op) => (
                  <div key={op} className="font-mono" style={{ border: '1px solid var(--border-subtle)', padding: '0.4rem 0.55rem', display: 'flex', justifyContent: 'space-between', fontSize: '0.72rem' }}>
                    <span style={{ color: 'var(--muted)' }}>{op}</span>
                    <strong style={{ color: Number(instRow[op] ?? 0) > 0 ? 'var(--accent)' : 'var(--text-2)' }}>{instRow[op] ?? 0}</strong>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
