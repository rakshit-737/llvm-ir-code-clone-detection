import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

const PAIR_NOTES: Record<string, string> = {
  Pair_1: 'Identical addition logic and identifiers; P2 changes whitespace, blank lines, comments, and Allman brace style. Lowers to identical IR (25 instructions).',
  Pair_2: 'Multiplication with renamed function/variables, commutative operand swap (rhs * lhs), split declaration, and different constants in main(). Identical opcode counts.',
  Pair_3: 'Subtraction with renamed identifiers plus two explicit zero-initializations (= 0) in P6, emitting 2 extra store instructions (9 vs. 7) while keeping sub = 1.',
  Pair_4: 'Maximum of two ints implemented differently: P7 uses an if-else diamond CFG (4 core blocks); P8 uses initialize-then-update (3 core blocks). Equivalent on all 11 tested inputs.',
  Pair_5: 'Addition vs. Multiplication: completely different arithmetic operators (add vs. mul), yet raw cosine hits 0.993 because of shared boilerplate!',
  Pair_6: 'Addition vs. Subtraction: distinct operators (add vs. sub), sharing identical stack/prologue structure.',
  Pair_7: 'Multiplication vs. Maximum: straight-line arithmetic vs. conditional comparison and branching (icmp + br).',
  Pair_8: 'Subtraction vs. Maximum: non-commutative arithmetic vs. conditional comparison and branching.',
};

export function TaxonomySection() {
  const [selectedId, setSelectedId] = useState('Pair_4');
  const pair = projectData.pairs.o0.find((p) => p.pair_id === selectedId)!;
  const pA = projectData.programs.find((p) => p.id === pair.program_a)!;
  const pB = projectData.programs.find((p) => p.id === pair.program_b)!;

  return (
    <section id="taxonomy" className="band">
      <div className="container">
        <SectionHeader
          index="07"
          label="Code Clone Taxonomy"
          title={<>All eight <em>benchmark pairs</em>, explained.</>}
          lead="Click any row in the primary DA1 benchmark table to inspect both C source files, their exact similarity distances, and the classification rationale."
        />

        {/* Compact taxonomy definitions */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1rem', marginBottom: '2rem', borderTop: '1px solid var(--border)', borderBottom: '1px solid var(--border)', paddingBlock: '1.1rem' }}>
          {[
            ['Type-1', 'Exact logic; formatting, whitespace, or comments differ.'],
            ['Type-2', 'Structurally identical; identifiers, literals, or order differ.'],
            ['Type-3', 'Equivalent goal; statements or branching structure modified.'],
            ['Non-clone', 'Different computational semantics or operator families.'],
          ].map(([t, d]) => (
            <div key={t}>
              <span className={`tag ${t === 'Non-clone' ? 'tag--neg' : 'tag--pos'}`} style={{ marginBottom: '0.4rem' }}>{t}</span>
              <p style={{ margin: 0, fontSize: '0.84rem', color: 'var(--text-2)', lineHeight: 1.5 }}>{d}</p>
            </div>
          ))}
        </div>

        {/* All 8 DA1 pairs table */}
        <div className="data-table-wrap" style={{ marginBottom: '1.5rem' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Pair</th>
                <th>Programs</th>
                <th>Label</th>
                <th>Classification</th>
                <th>DA1 Reason</th>
                <th className="num">Cos (All)</th>
                <th className="num">Cos (Sem)</th>
                <th className="num">Jac (Sem)</th>
                <th className="num">CFG Sim</th>
                <th className="num">L2 (Inst)</th>
              </tr>
            </thead>
            <tbody>
              {projectData.pairs.o0.map((r) => {
                const isSel = r.pair_id === selectedId;
                return (
                  <tr
                    key={r.pair_id}
                    className={`clickable ${isSel ? 'selected' : ''}`}
                    onClick={() => setSelectedId(r.pair_id)}
                    tabIndex={0}
                    onKeyDown={(e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); setSelectedId(r.pair_id); } }}
                  >
                    <td className="primary font-mono">{r.pair_id.replace('_', ' ')}</td>
                    <td className="font-mono">{r.program_a}–{r.program_b}</td>
                    <td className="font-mono">{r.label}</td>
                    <td>
                      <span className={`tag ${r.label === 1 ? 'tag--pos' : 'tag--neg'}`}>{r.clone_type}</span>
                    </td>
                    <td>{r.reason}</td>
                    <td className="num">{r.cosine_sim_instructions.toFixed(3)}</td>
                    <td className="num" style={{ color: r.label === 1 ? 'var(--accent)' : 'var(--neg)' }}>{r.cosine_sim_semantic.toFixed(3)}</td>
                    <td className="num">{r.jaccard_sim_semantic.toFixed(3)}</td>
                    <td className="num">{r.cfg_structural_similarity.toFixed(3)}</td>
                    <td className="num">{r.euclidean_dist_instructions.toFixed(3)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Selected pair inspector */}
        <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.25rem' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '0.75rem', marginBottom: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <span className="font-mono" style={{ fontSize: '0.88rem', color: 'var(--text)', fontWeight: 500 }}>
                {pair.pair_id.replace('_', ' ')}: {pair.program_a}–{pair.program_b}
              </span>
              <span className={`tag ${pair.label === 1 ? 'tag--pos' : 'tag--neg'}`}>
                {pair.label === 1 ? `Clone · ${pair.clone_type}` : 'Non-clone · y = 0'}
              </span>
            </div>
            <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--muted)' }}>
              Manhattan L1 = {pair.manhattan_dist_instructions.toFixed(1)} · Hybrid Score = {pair.hybrid_similarity_score.toFixed(3)}
            </span>
          </div>
          <p className="prose-p" style={{ fontSize: '0.9rem', maxWidth: '80ch', marginBottom: '1rem' }}>
            {PAIR_NOTES[pair.pair_id]}
          </p>
          <div className="split-2">
            <CodeBlock code={pA.cSource} lang="c" title={`${pA.id} · ${pA.cFile}`} meta={pA.sampleOutput} maxHeight={460} />
            <CodeBlock code={pB.cSource} lang="c" title={`${pB.id} · ${pB.cFile}`} meta={pB.sampleOutput} maxHeight={460} />
          </div>
        </div>
      </div>
    </section>
  );
}
