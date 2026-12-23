import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

const COMPARISONS = [
  { id: 'Pair_1', a: 'P1', b: 'P2', tab: 'Type-1 · P1 vs P2', note: 'Different whitespace, comments, blank lines, and Allman vs. K&R braces. Clang emits identical 25-instruction LLVM IR for both.' },
  { id: 'Pair_2', a: 'P3', b: 'P4', tab: 'Type-2 · P3 vs P4', note: 'Renamed function/variables, commutative operand swap (rhs * lhs), split declaration & assignment, and different literals in main(). Opcode histograms remain identical.' },
  { id: 'Pair_3', a: 'P5', b: 'P6', tab: 'Type-2 · P5 vs P6', note: 'Renamed identifiers plus explicit zero-initialization (= 0) in P6, adding exactly two extra store instructions (27 vs. 25) while keeping sub = 1.' },
  { id: 'Pair_4', a: 'P7', b: 'P8', tab: 'Type-3 · P7 vs P8', note: 'P7 uses a full if-else branch (diamond CFG, 4 core blocks); P8 uses initialize-then-update (triangle CFG, 3 core blocks). Same max(a, b) semantics.' },
];

const FAILURES = [
  ['Formatting & Comments', 'Line breaks, indentation, Allman vs. K&R braces, inline notes.'],
  ['Identifier Renaming', 'Changed function, parameter, and local variable names.'],
  ['Expression Reordering', 'Commutative swaps (a * b vs. b * a) or split declaration/assignment.'],
  ['Branch Restructuring', 'if-else diamond versus initialize-then-update single if.'],
];

export function ProblemSection() {
  const [selected, setSelected] = useState(0);
  const [layer, setLayer] = useState<'c' | 'ir'>('c');
  const comp = COMPARISONS[selected];
  const pA = projectData.programs.find((p) => p.id === comp.a)!;
  const pB = projectData.programs.find((p) => p.id === comp.b)!;
  const pair = projectData.pairs.o0.find((p) => p.pair_id === comp.id)!;

  return (
    <section id="problem" className="band">
      <div className="container">
        <div className="split-asymmetric" style={{ marginBottom: '2.75rem' }}>
          <div>
            <SectionHeader
              index="01"
              label="The Problem"
              title={<>Why raw source text <em>misses</em> equivalence.</>}
            />
          </div>
          <div style={{ paddingTop: '0.5rem' }}>
            <p className="prose-p">
              Surface-level clone detectors compare characters or token sequences. The moment a developer hits
              auto-format, renames <code>first_value</code> to <code>lhs</code>, or replaces an <code>if-else</code>{' '}
              with a single guarded update, naive text similarity collapses—even though the machine performs the exact
              same computation.
            </p>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0, 1fr))', gap: '0.9rem 1.5rem', marginTop: '1.25rem' }}>
              {FAILURES.map(([k, v], i) => (
                <div key={k} style={{ borderTop: '1px solid var(--border)', paddingTop: '0.65rem' }}>
                  <div className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--accent)', letterSpacing: '0.08em' }}>
                    0{i + 1} · {k}
                  </div>
                  <p style={{ fontSize: '0.84rem', color: 'var(--text-2)', margin: '0.25rem 0 0', lineHeight: 1.5 }}>{v}</p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Before / After interactive viewer */}
        <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.35rem' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', borderBottom: '1px solid var(--border)', paddingBottom: '0.75rem', marginBottom: '1.1rem' }}>
            <div className="tab-bar" role="tablist" aria-label="Clone transformation examples" style={{ borderBottom: 'none' }}>
              {COMPARISONS.map((c, i) => (
                <button
                  key={c.id}
                  type="button"
                  role="tab"
                  aria-selected={i === selected}
                  className={`tab-btn ${i === selected ? 'tab-btn--active' : ''}`}
                  onClick={() => setSelected(i)}
                >
                  {c.tab}
                </button>
              ))}
            </div>

            <div className="seg-group" role="group" aria-label="Representation layer">
              <button
                type="button"
                className={`seg-btn ${layer === 'c' ? 'seg-btn--active' : ''}`}
                onClick={() => setLayer('c')}
              >
                Source C11
              </button>
              <button
                type="button"
                className={`seg-btn ${layer === 'ir' ? 'seg-btn--active' : ''}`}
                onClick={() => setLayer('ir')}
              >
                Clang -O0 IR
              </button>
            </div>
          </div>

          <div className="split-2">
            <CodeBlock
              code={layer === 'c' ? pA.cSource : pA.irO0Core}
              lang={layer === 'c' ? 'c' : 'llvm'}
              title={layer === 'c' ? `c_programs/${pA.cFile}` : `llvm_ir/${pA.llFile} (@${pA.coreFn})`}
              meta={pA.cloneRole}
              maxHeight={520}
            />
            <CodeBlock
              code={layer === 'c' ? pB.cSource : pB.irO0Core}
              lang={layer === 'c' ? 'c' : 'llvm'}
              title={layer === 'c' ? `c_programs/${pB.cFile}` : `llvm_ir/${pB.llFile} (@${pB.coreFn})`}
              meta={pB.cloneRole}
              maxHeight={520}
            />
          </div>

          <div style={{ marginTop: '1rem', display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', borderTop: '1px solid var(--border-subtle)', paddingTop: '0.85rem' }}>
            <p style={{ margin: 0, fontSize: '0.88rem', color: 'var(--text-2)', maxWidth: '72ch' }}>
              <strong style={{ color: 'var(--text)' }}>Observation:</strong> {comp.note}
            </p>
            <div style={{ display: 'flex', gap: '1rem', fontFamily: 'var(--font-mono)', fontSize: '0.74rem' }}>
              <span style={{ color: 'var(--muted)' }}>
                sem. cos <strong style={{ color: 'var(--accent)' }}>{pair.cosine_sim_semantic.toFixed(3)}</strong>
              </span>
              <span style={{ color: 'var(--muted)' }}>
                L2 <strong style={{ color: 'var(--text)' }}>{pair.euclidean_dist_instructions.toFixed(3)}</strong>
              </span>
              <span style={{ color: 'var(--muted)' }}>
                CFG sim <strong style={{ color: 'var(--tech)' }}>{pair.cfg_structural_similarity.toFixed(3)}</strong>
              </span>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
