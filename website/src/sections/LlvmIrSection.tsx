import { useState } from 'react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

const CONCEPTS = [
  ['Intermediate Representation', 'A target-independent middle ground between high-level C syntax and CPU machine code.'],
  ['SSA Form', 'Every virtual register (%0, %cmp) is assigned once statically, making def-use chains explicit.'],
  ['Basic Blocks', 'Straight-line sequences with one entry label and exactly one exit terminator instruction.'],
  ['Opaque Pointers (ptr)', 'LLVM 22 removes i32* suffixes; element types appear directly on load and store instructions.'],
];

export function LlvmIrSection() {
  const [progId, setProgId] = useState('P7');
  const [opt, setOpt] = useState<'o0' | 'o2'>('o0');
  const [scope, setScope] = useState<'core' | 'module'>('core');

  const prog = projectData.programs.find((p) => p.id === progId)!;
  const instRowO0 = projectData.features.instructionO0.find((r) => r.program_id === progId)!;
  const instRowO2 = projectData.features.instructionO2.find((r) => r.program_id === progId)!;
  const cfgRowO0 = projectData.features.cfgO0.find((r) => r.program_id === progId)!;
  const cfgRowO2 = projectData.features.cfgO2.find((r) => r.program_id === progId)!;

  const activeInst = opt === 'o0' ? instRowO0 : instRowO2;
  const activeCfg = opt === 'o0' ? cfgRowO0 : cfgRowO2;
  const irCode =
    opt === 'o0'
      ? scope === 'core' ? prog.irO0Core : prog.irO0Module
      : scope === 'core' ? prog.irO2Core : prog.irO2Module;

  return (
    <section id="llvm-ir" className="band">
      <div className="container">
        <SectionHeader
          index="03"
          label="Understanding LLVM IR"
          title={<>Inside Clang’s <em>real emitted</em> intermediate representation.</>}
          lead="Every snippet below is read directly from the repository’s compiled .ll files—never mocked or hand-simplified. Switch programs and toggle -O0 against -O2 to inspect how optimization reshapes the IR."
        />

        {/* Concept strip */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: '1.25rem', marginBottom: '2.5rem', borderTop: '1px solid var(--border)', paddingTop: '1.25rem' }}>
          {CONCEPTS.map(([term, desc]) => (
            <div key={term}>
              <div className="font-mono" style={{ fontSize: '0.73rem', color: 'var(--tech)', marginBottom: '0.3rem' }}>
                {term}
              </div>
              <p style={{ margin: 0, fontSize: '0.86rem', color: 'var(--text-2)', lineHeight: 1.55 }}>{desc}</p>
            </div>
          ))}
        </div>

        {/* Interactive controls */}
        <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', marginBottom: '1rem' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.35rem' }} role="tablist" aria-label="Select program">
            {projectData.programs.map((p) => (
              <button
                key={p.id}
                type="button"
                role="tab"
                aria-selected={p.id === progId}
                onClick={() => setProgId(p.id)}
                className="font-mono"
                style={{
                  background: p.id === progId ? 'var(--accent-dim)' : 'transparent',
                  border: `1px solid ${p.id === progId ? 'var(--accent-line)' : 'var(--border)'}`,
                  color: p.id === progId ? 'var(--accent)' : 'var(--text-2)',
                  padding: '0.38rem 0.72rem',
                  fontSize: '0.74rem',
                }}
              >
                {p.id}
              </button>
            ))}
          </div>

          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.65rem' }}>
            <div className="seg-group" role="group" aria-label="Optimization level">
              <button type="button" className={`seg-btn ${opt === 'o0' ? 'seg-btn--active' : ''}`} onClick={() => setOpt('o0')}>
                -O0 Unoptimized
              </button>
              <button type="button" className={`seg-btn ${opt === 'o2' ? 'seg-btn--active' : ''}`} onClick={() => setOpt('o2')}>
                -O2 Optimized
              </button>
            </div>
            <div className="seg-group" role="group" aria-label="IR scope">
              <button type="button" className={`seg-btn ${scope === 'core' ? 'seg-btn--active' : ''}`} onClick={() => setScope('core')}>
                Core fn
              </button>
              <button type="button" className={`seg-btn ${scope === 'module' ? 'seg-btn--active' : ''}`} onClick={() => setScope('module')}>
                + main()
              </button>
            </div>
          </div>
        </div>

        {/* Live telemetry strip */}
        <div
          className="font-mono"
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: '0.75rem 2rem',
            padding: '0.65rem 1rem',
            border: '1px solid var(--border)',
            borderBottom: 'none',
            background: 'var(--bg-2)',
            fontSize: '0.73rem',
          }}
        >
          <span style={{ color: 'var(--text)' }}>{prog.label}</span>
          <span style={{ color: 'var(--muted)' }}>
            total inst <strong style={{ color: 'var(--accent)' }}>{activeInst.total_instructions}</strong>
            {opt === 'o2' && <span style={{ color: 'var(--tech)' }}> (from {instRowO0.total_instructions})</span>}
          </span>
          <span style={{ color: 'var(--muted)' }}>
            basic blocks <strong style={{ color: 'var(--text)' }}>{activeCfg.num_basic_blocks}</strong>
          </span>
          <span style={{ color: 'var(--muted)' }}>
            mem ops <strong style={{ color: 'var(--text)' }}>{Number(activeInst.alloca) + Number(activeInst.load) + Number(activeInst.store)}</strong>
          </span>
          <span style={{ color: 'var(--muted)' }}>
            unique opcodes <strong style={{ color: 'var(--text)' }}>{activeInst.unique_opcodes}</strong>
          </span>
        </div>

        <div className="split-2" style={{ gap: 0, border: '1px solid var(--border)' }}>
          <div style={{ borderRight: '1px solid var(--border)' }}>
            <CodeBlock code={prog.cSource} lang="c" title={`c_programs/${prog.cFile}`} meta={prog.sampleOutput} maxHeight={420} />
          </div>
          <div>
            <CodeBlock
              code={irCode}
              lang="llvm"
              title={`${opt === 'o0' ? 'llvm_ir' : 'llvm_ir/optimized_O2'}/${prog.llFile}`}
              meta={`Clang 22.1.8 · ${opt === 'o0' ? '-O0' : '-O2'}`}
              maxHeight={420}
            />
          </div>
        </div>
      </div>
    </section>
  );
}
