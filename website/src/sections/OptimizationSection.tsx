import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

export function OptimizationSection() {
  const o0 = projectData.features.instructionO0;
  const o2 = projectData.features.instructionO2;
  const p7 = projectData.programs.find((p) => p.id === 'P7')!;
  const p8 = projectData.programs.find((p) => p.id === 'P8')!;

  return (
    <section id="optimization" className="band band--alt">
      <div className="container">
        <SectionHeader
          index="10"
          label="Compiler Optimization Study"
          title={<>What <em>Clang -O2</em> erases—and canonicalizes.</>}
          lead="Optimization passes dramatically compress unoptimized IR. On P1–P8, mem2reg removes 100% of stack allocations, loads, and stores, while LLVM 22 collapses both P7 and P8 into an identical intrinsic call."
        />

        {/* Key compression numbers */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '1.25rem', marginBottom: '2.25rem', borderTop: '1px solid var(--border)', paddingTop: '1.1rem' }}>
          {[
            ['25–31 → 4', 'Total instructions per module (-O0 → -O2)'],
            ['100%', 'alloca / load / store eliminated by mem2reg'],
            ['5 / 4 → 2', 'Basic blocks in P7 / P8 (1 core block each)'],
            ['@llvm.smax.i32', 'Unified intrinsic emitted for both P7 and P8'],
          ].map(([big, lbl]) => (
            <div key={big}>
              <div className="font-display" style={{ fontSize: 'clamp(1.75rem, 2.5vw, 2.25rem)', color: 'var(--accent)', lineHeight: 1.05 }}>{big}</div>
              <div className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--text-2)', marginTop: '0.3rem', lineHeight: 1.4 }}>{lbl}</div>
            </div>
          ))}
        </div>

        {/* SVG compression comparison */}
        <div style={{ border: '1px solid var(--border)', background: 'var(--bg)', padding: '1.25rem', marginBottom: '1.75rem' }}>
          <div className="font-mono" style={{ fontSize: '0.69rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.7rem' }}>
            Total LLVM Instructions per Module · -O0 vs. -O2 (Clang 22.1.8)
          </div>
          <svg viewBox="0 0 740 215" width="100%" role="img" aria-label="Total LLVM instructions at -O0 versus -O2 for P1 through P8">
            {[0, 10, 20, 30].map((t) => {
              const y = 175 - (t / 34) * 145;
              return (
                <g key={t}>
                  <line x1={44} y1={y} x2={720} y2={y} stroke="rgba(255,255,255,0.08)" />
                  <text x={36} y={y + 4} textAnchor="end" fill="#696E77" fontFamily="IBM Plex Mono" fontSize="9.5">{t}</text>
                </g>
              );
            })}
            {o0.map((r0, i) => {
              const r2 = o2[i];
              const gx = 68 + i * 82;
              const h0 = (Number(r0.total_instructions) / 34) * 145;
              const h2 = (Number(r2.total_instructions) / 34) * 145;
              return (
                <g key={String(r0.program_id)}>
                  <rect x={gx} y={175 - h0} width={22} height={h0} fill="#8EA6B8" opacity="0.88" />
                  <text x={gx + 11} y={170 - h0} textAnchor="middle" fill="#8EA6B8" fontFamily="IBM Plex Mono" fontSize="9">{r0.total_instructions}</text>
                  <rect x={gx + 26} y={175 - h2} width={22} height={h2} fill="#D6A96C" />
                  <text x={gx + 37} y={170 - h2} textAnchor="middle" fill="#D6A96C" fontFamily="IBM Plex Mono" fontSize="9">{r2.total_instructions}</text>
                  <text x={gx + 24} y={196} textAnchor="middle" fill="#F1EFE9" fontFamily="IBM Plex Mono" fontSize="10.5">{r0.program_id}</text>
                </g>
              );
            })}
          </svg>
        </div>

        {/* Side-by-side canonicalized IR */}
        <div className="split-2">
          <CodeBlock code={p7.irO2Core} lang="llvm" title="llvm_ir/optimized_O2/P7_maximum.ll (-O2)" meta="was 4 basic blocks" />
          <CodeBlock code={p8.irO2Core} lang="llvm" title="llvm_ir/optimized_O2/P8_maximum.ll (-O2)" meta="was 3 basic blocks" />
        </div>
      </div>
    </section>
  );
}
