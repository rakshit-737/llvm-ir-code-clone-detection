import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';

export function BoilerplateSection() {
  const [mode, setMode] = useState<'slope' | 'raw' | 'semantic'>('slope');
  const [hoverPair, setHoverPair] = useState<string | null>('Pair_5');
  const pairs = projectData.pairs.o0;

  const p1p3 = pairs.find((p) => p.pair_id === 'Pair_5')!;
  const p1p5 = pairs.find((p) => p.pair_id === 'Pair_6')!;
  const p5p6 = pairs.find((p) => p.pair_id === 'Pair_3')!;

  const chartW = 760;
  const chartH = 340;
  const padL = 112;
  const padR = 52;
  const padT = 36;
  const padB = 46;
  const plotW = chartW - padL - padR;
  const xOf = (v: number) => padL + v * plotW;

  const hovered = pairs.find((p) => p.pair_id === hoverPair);

  // Average boilerplate share in -O0 IR (alloca + load + store + ret + call)
  const boilerplateShare = projectData.features.instructionO0.map((r) => {
    const bp = Number(r.alloca) + Number(r.load) + Number(r.store) + Number(r.ret) + Number(r.call);
    const tot = Number(r.total_instructions);
    return { id: String(r.program_id), bp, sem: tot - bp, tot, pct: (bp / tot) * 100 };
  });

  return (
    <section
      id="boilerplate"
      className="band band--alt"
      style={{ borderTop: '1px solid var(--accent-line)', borderBottom: '1px solid var(--accent-line)' }}
    >
      <div className="container">
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'flex-end', justifyContent: 'space-between', gap: '1.5rem', marginBottom: '2.25rem' }}>
          <div style={{ maxWidth: '64ch' }}>
            <SectionHeader
              index="08"
              label="Central Research Finding"
              title={<>The <em>boilerplate</em> problem.</>}
              lead="Raw instruction cosine similarity can look reassuring—until non-clones outrank real clones. Shared stack-allocation and call-prologue instructions swamp unoptimized IR vectors."
            />
          </div>
          <div style={{ paddingBottom: '2rem' }}>
            <div className="seg-group" role="group" aria-label="Similarity view mode">
              <button type="button" className={`seg-btn ${mode === 'slope' ? 'seg-btn--active' : ''}`} onClick={() => setMode('slope')}>Raw → Semantic</button>
              <button type="button" className={`seg-btn ${mode === 'raw' ? 'seg-btn--active' : ''}`} onClick={() => setMode('raw')}>Raw Only</button>
              <button type="button" className={`seg-btn ${mode === 'semantic' ? 'seg-btn--active' : ''}`} onClick={() => setMode('semantic')}>Semantic Only</button>
            </div>
          </div>
        </div>

        {/* Callout numeric triptych */}
        <div
          style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fit, minmax(210px, 1fr))',
            gap: '1.25rem',
            marginBottom: '2rem',
            borderTop: '1px solid var(--border)',
            borderBottom: '1px solid var(--border)',
            paddingBlock: '1.25rem',
          }}
        >
          {[
            { pair: 'P1–P3 (Non-clone)', raw: p1p3.cosine_sim_instructions, sem: p1p3.cosine_sim_semantic, neg: true },
            { pair: 'P1–P5 (Non-clone)', raw: p1p5.cosine_sim_instructions, sem: p1p5.cosine_sim_semantic, neg: true },
            { pair: 'P5–P6 (Type-2 Clone)', raw: p5p6.cosine_sim_instructions, sem: p5p6.cosine_sim_semantic, neg: false },
          ].map((item) => (
            <div key={item.pair}>
              <div className="font-mono" style={{ fontSize: '0.68rem', letterSpacing: '0.1em', color: item.neg ? 'var(--neg)' : 'var(--accent)', textTransform: 'uppercase' }}>
                {item.pair}
              </div>
              <div style={{ display: 'flex', alignItems: 'baseline', gap: '0.65rem', marginTop: '0.35rem' }}>
                <span className="font-display" style={{ fontSize: '2.15rem', lineHeight: 1, color: 'var(--text-2)' }}>
                  {item.raw.toFixed(3)}
                </span>
                <span className="font-mono" style={{ color: 'var(--muted)', fontSize: '0.8rem' }}>→</span>
                <span className="font-display" style={{ fontSize: '2.15rem', lineHeight: 1, color: item.neg ? 'var(--neg)' : 'var(--accent)' }}>
                  {item.sem.toFixed(3)}
                </span>
              </div>
              <div className="font-mono" style={{ fontSize: '0.66rem', color: 'var(--muted)', marginTop: '0.2rem' }}>
                raw all-10 cosine → semantic cosine
              </div>
            </div>
          ))}
        </div>

        {/* Interactive Dumbbell / Dot Plot */}
        <div className="split-asymmetric" style={{ gridTemplateColumns: 'minmax(0, 8fr) minmax(0, 4fr)', gap: '1.75rem' }}>
          <div style={{ border: '1px solid var(--border-strong)', background: 'var(--bg)', padding: '1.25rem' }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', gap: '0.5rem', marginBottom: '0.75rem' }}>
              <span className="font-mono" style={{ fontSize: '0.69rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--muted)' }}>
                Cosine Similarity Shift Across All 8 DA1 Pairs (clone_pairs.csv)
              </span>
              <div className="font-mono" style={{ display: 'flex', gap: '1rem', fontSize: '0.67rem', color: 'var(--text-2)' }}>
                <span><span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', border: '1.5px solid var(--tech)', marginRight: 5 }} />Raw (all 10)</span>
                <span><span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', background: 'var(--accent)', marginRight: 5 }} />Clone (sem.)</span>
                <span><span style={{ display: 'inline-block', width: 8, height: 8, borderRadius: '50%', background: 'var(--neg)', marginRight: 5 }} />Non-clone (sem.)</span>
              </div>
            </div>

            <svg viewBox={`0 0 ${chartW} ${chartH}`} width="100%" role="img" aria-label="Dumbbell chart comparing raw cosine similarity versus semantic cosine similarity for 8 pairs">
              {/* Vertical grid ticks */}
              {[0, 0.2, 0.4, 0.6, 0.8, 1.0].map((t) => (
                <g key={t}>
                  <line x1={xOf(t)} y1={padT} x2={xOf(t)} y2={chartH - padB} stroke="rgba(255,255,255,0.08)" strokeDasharray={t === 0 || t === 1 ? undefined : '2 4'} />
                  <text x={xOf(t)} y={chartH - padB + 18} textAnchor="middle" fill="#696E77" fontFamily="IBM Plex Mono" fontSize="10">
                    {t.toFixed(1)}
                  </text>
                </g>
              ))}
              <text x={padL + plotW / 2} y={chartH - 6} textAnchor="middle" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="10">
                Cosine Similarity (0 = orthogonal, 1 = identical direction)
              </text>

              {pairs.map((p, i) => {
                const y = padT + 20 + i * 31;
                const xRaw = xOf(p.cosine_sim_instructions);
                const xSem = xOf(p.cosine_sim_semantic);
                const color = p.label === 1 ? '#D6A96C' : '#C97A7E';
                const isHover = hoverPair === p.pair_id;
                return (
                  <g
                    key={p.pair_id}
                    style={{ cursor: 'pointer' }}
                    onMouseEnter={() => setHoverPair(p.pair_id)}
                    onClick={() => setHoverPair(p.pair_id)}
                  >
                    {isHover && (
                      <rect x={8} y={y - 13} width={chartW - 16} height={26} fill="rgba(255,255,255,0.03)" />
                    )}
                    <text x={padL - 12} y={y + 4} textAnchor="end" fill={isHover ? '#F1EFE9' : '#A2A5AB'} fontFamily="IBM Plex Mono" fontSize="11">
                      {p.program_a}–{p.program_b} <tspan fill="#696E77" fontSize="9.2">({p.clone_type === 'Non-clone' ? 'NC' : p.clone_type.replace('Type-', 'T')})</tspan>
                    </text>

                    {mode === 'slope' && (
                      <line
                        x1={xRaw} y1={y} x2={xSem} y2={y}
                        stroke={color} strokeWidth={p.label === 0 ? 2 : 1.5}
                        strokeOpacity={isHover ? 1 : 0.72}
                      />
                    )}
                    {(mode === 'slope' || mode === 'raw') && (
                      <circle cx={xRaw} cy={y} r={isHover ? 6.5 : 5} fill="#090A0C" stroke="#8EA6B8" strokeWidth="1.8" />
                    )}
                    {(mode === 'slope' || mode === 'semantic') && (
                      <circle cx={xSem} cy={y} r={isHover ? 6.8 : 5.4} fill={color} />
                    )}
                    {isHover && (
                      <text
                        x={p.label === 0 ? xSem + 12 : xSem - 12}
                        y={y + 4}
                        textAnchor={p.label === 0 ? 'start' : 'end'}
                        fill={color}
                        fontFamily="IBM Plex Mono"
                        fontSize="10"
                        fontWeight="600"
                      >
                        {mode === 'raw' ? p.cosine_sim_instructions.toFixed(3) : p.cosine_sim_semantic.toFixed(3)}
                      </text>
                    )}
                  </g>
                );
              })}
            </svg>

            {hovered && (
              <div className="font-mono" style={{ marginTop: '0.6rem', paddingTop: '0.6rem', borderTop: '1px solid var(--border-subtle)', fontSize: '0.73rem', color: 'var(--text-2)' }}>
                <strong style={{ color: 'var(--text)' }}>{hovered.program_a}–{hovered.program_b}</strong> ({hovered.clone_type}) · Raw cosine: <strong>{hovered.cosine_sim_instructions.toFixed(6)}</strong> · Semantic cosine:{' '}
                <strong style={{ color: hovered.label === 1 ? 'var(--accent)' : 'var(--neg)' }}>{hovered.cosine_sim_semantic.toFixed(6)}</strong> · Semantic Jaccard: <strong>{hovered.jaccard_sim_semantic.toFixed(3)}</strong>
              </div>
            )}
          </div>

          {/* Boilerplate share column */}
          <div style={{ border: '1px solid var(--border)', background: 'var(--bg)', padding: '1.25rem' }}>
            <div className="font-mono" style={{ fontSize: '0.69rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--muted)', marginBottom: '0.75rem' }}>
              Why It Happens · Boilerplate Share (-O0)
            </div>
            <p style={{ fontSize: '0.84rem', color: 'var(--text-2)', lineHeight: 1.55, margin: '0 0 1rem' }}>
              Between <strong style={{ color: 'var(--text)' }}>87% and 96%</strong> of every unoptimized module consists of shared{' '}
              <code style={{ fontFamily: 'var(--font-mono)', fontSize: '0.82em', color: 'var(--tech)' }}>alloca / load / store / ret / call</code>{' '}
              instructions.
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.52rem' }}>
              {boilerplateShare.map((b) => (
                <div key={b.id} style={{ display: 'grid', gridTemplateColumns: '32px minmax(0, 1fr) 46px', alignItems: 'center', gap: '0.55rem' }}>
                  <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--text)' }}>{b.id}</span>
                  <div style={{ display: 'flex', height: 11, background: 'var(--surface)' }}>
                    <div style={{ width: `${b.pct}%`, background: 'var(--tech)', opacity: 0.72 }} title={`Boilerplate: ${b.bp}/${b.tot}`} />
                    <div style={{ width: `${100 - b.pct}%`, background: 'var(--accent)' }} title={`Semantic: ${b.sem}/${b.tot}`} />
                  </div>
                  <span className="font-mono" style={{ fontSize: '0.69rem', color: 'var(--muted)', textAlign: 'right' }}>{b.pct.toFixed(0)}%</span>
                </div>
              ))}
            </div>
            <div className="font-mono" style={{ display: 'flex', gap: '1rem', fontSize: '0.66rem', color: 'var(--muted)', marginTop: '0.9rem' }}>
              <span><span style={{ display: 'inline-block', width: 8, height: 8, background: 'var(--tech)', opacity: 0.75, marginRight: 5 }} />Boilerplate</span>
              <span><span style={{ display: 'inline-block', width: 8, height: 8, background: 'var(--accent)', marginRight: 5 }} />Semantic ops</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
