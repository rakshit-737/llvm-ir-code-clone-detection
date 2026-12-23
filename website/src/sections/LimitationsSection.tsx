import { SectionHeader } from '../components/SectionHeader';

const LIMITATIONS = [
  ['Small Primary Benchmark (N = 8)', 'One misclassified pair swings accuracy by ±12.5%, leaving wide Wilson 95% confidence intervals ([0.68, 1.00]).'],
  ['Limited Operation Diversity', 'Single-module integer functions without loops, heap pointers, structs, recursion, or multi-file linkage.'],
  ['Opcode-Only Blind Spots', 'Cannot distinguish icmp sgt (max) from icmp slt (min), or @llvm.smax from @llvm.smin, without operand/callee identity.'],
  ['Optimization Canonicalization', '-O2 erases Type-3 CFG differences (P7 and P8 merge) and collapses distinct idioms into identical call counts.'],
  ['No Data-Flow Ordering', 'Bag-of-opcodes ignores operand order (a − b vs. b − a) and expression-tree nesting depth.'],
];

const ROADMAP = [
  ['LLVM Comparison Predicates', 'Include predicate-qualified opcodes (icmp_sgt, icmp_slt, icmp_eq, icmp_ne) during IR extraction.'],
  ['Intrinsic Callee Identities', 'Track exact intrinsic targets (@llvm.smax, @llvm.smin, @llvm.abs) instead of bucketing all calls together.'],
  ['SSA Def-Use & PDGs', 'Augment NetworkX CFGs with SSA data-dependence edges to build full Program Dependence Graphs.'],
  ['Graph Neural Networks', 'Apply Graph Isomorphism Networks (GIN) or IR2Vec embeddings directly over PDG nodes and edges.'],
  ['Sub-Quadratic Indexing', 'Add MinHash / Locality-Sensitive Hashing (LSH) to scale pair retrieval beyond O(n²).'],
  ['External Benchmarks', 'Evaluate under strict project-disjoint splits on POJ-104 (OJClone) and BigCloneBench.'],
];

export function LimitationsSection() {
  return (
    <section id="limitations" className="band band--alt">
      <div className="container">
        <SectionHeader
          index="12"
          label="Limitations & Future Work"
          title={<>Honest boundaries and <em>next steps</em>.</>}
          lead="Distinguishing what the current pipeline actually implements and observes from what remains proposed research work."
        />

        <div className="split-2" style={{ gap: '2.5rem' }}>
          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.1rem', paddingBottom: '0.65rem', borderBottom: '1px solid rgba(201,122,126,0.4)' }}>
              <span className="tag tag--neg">Observed</span>
              <span className="font-mono" style={{ fontSize: '0.74rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'var(--text)' }}>Current Limitations</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {LIMITATIONS.map(([title, desc], i) => (
                <div key={title} style={{ display: 'grid', gridTemplateColumns: '28px minmax(0, 1fr)', gap: '0.75rem' }}>
                  <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--neg)', paddingTop: '0.15rem' }}>0{i + 1}</span>
                  <div>
                    <div style={{ fontSize: '0.94rem', fontWeight: 500, color: 'var(--text)' }}>{title}</div>
                    <p style={{ margin: '0.2rem 0 0', fontSize: '0.86rem', color: 'var(--text-2)', lineHeight: 1.55 }}>{desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.1rem', paddingBottom: '0.65rem', borderBottom: '1px solid var(--accent-line)' }}>
              <span className="tag tag--pos">Proposed Work</span>
              <span className="font-mono" style={{ fontSize: '0.74rem', letterSpacing: '0.08em', textTransform: 'uppercase', color: 'var(--text)' }}>Future Enhancements</span>
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
              {ROADMAP.map(([title, desc], i) => (
                <div key={title} style={{ display: 'grid', gridTemplateColumns: '28px minmax(0, 1fr)', gap: '0.75rem' }}>
                  <span className="font-mono" style={{ fontSize: '0.72rem', color: 'var(--accent)', paddingTop: '0.15rem' }}>0{i + 1}</span>
                  <div>
                    <div style={{ fontSize: '0.94rem', fontWeight: 500, color: 'var(--text)' }}>{title}</div>
                    <p style={{ margin: '0.2rem 0 0', fontSize: '0.86rem', color: 'var(--text-2)', lineHeight: 1.55 }}>{desc}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
