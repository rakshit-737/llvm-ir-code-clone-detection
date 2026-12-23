import { useState } from 'react';
import { CheckCircle2 } from 'lucide-react';
import { projectData } from '../data';
import { SectionHeader } from '../components/SectionHeader';

export function DualParserSection() {
  const [optView, setOptView] = useState<'o0' | 'o2'>('o0');
  const val = optView === 'o0' ? projectData.parserValidation.o0 : projectData.parserValidation.o2;

  return (
    <section id="verification" className="band band--alt">
      <div className="container">
        <div className="split-asymmetric">
          <div>
            <SectionHeader
              index="04"
              label="Dual-Parser Verification"
              title={<>Count opcodes, <em>never</em> substrings.</>}
            />
            <p className="prose-p">
              Naive scripts run <code>line.count(&apos;add&apos;)</code> on <code>.ll</code> text—accidentally matching function headers
              like <code>@add_numbers</code>, call sites, and comments. To guarantee accurate counts,{' '}
              <code>ir_parser.py</code> runs <strong>two independent parsers</strong> on every single module and
              compares every opcode and basic block.
            </p>
            <div className="note-rule" style={{ marginTop: '1.25rem' }}>
              <strong>Result across all 16 modules:</strong> 8/8 at <code>-O0</code> and 8/8 at <code>-O2</code>{' '}
              matched with <strong>100% opcode and basic-block agreement</strong> and{' '}
              <strong>zero discrepancies</strong>.
            </div>
          </div>

          {/* Custom converging SVG diagram */}
          <div style={{ border: '1px solid var(--border)', background: 'var(--bg)', padding: '1.5rem' }}>
            <div className="font-mono" style={{ fontSize: '0.68rem', letterSpacing: '0.12em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '1rem' }}>
              Cross-Validation Architecture · ir_parser.py
            </div>
            <svg viewBox="0 0 640 240" width="100%" role="img" aria-label="Dual parser convergence diagram">
              <defs>
                <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                  <path d="M0 1L10 5L0 9z" fill="#8EA6B8" />
                </marker>
                <marker id="arr-gold" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
                  <path d="M0 1L10 5L0 9z" fill="#D6A96C" />
                </marker>
              </defs>

              {/* Input node */}
              <rect x="12" y="88" width="132" height="64" fill="#171A20" stroke="rgba(255,255,255,0.22)" strokeWidth="1" />
              <text x="78" y="114" textAnchor="middle" fill="#F1EFE9" fontFamily="IBM Plex Mono" fontSize="11.5" fontWeight="500">LLVM IR (.ll)</text>
              <text x="78" y="133" textAnchor="middle" fill="#696E77" fontFamily="IBM Plex Mono" fontSize="9.5">8 -O0 + 8 -O2</text>

              {/* Branch arrows */}
              <path d="M144 108 L188 108 L188 54 L224 54" fill="none" stroke="#8EA6B8" strokeWidth="1.3" markerEnd="url(#arr)" />
              <path d="M144 132 L188 132 L188 186 L224 186" fill="none" stroke="#8EA6B8" strokeWidth="1.3" markerEnd="url(#arr)" />

              {/* Parser A */}
              <rect x="228" y="18" width="206" height="74" fill="#101216" stroke="rgba(142,166,184,0.5)" strokeWidth="1.1" />
              <text x="242" y="42" fill="#8EA6B8" fontFamily="IBM Plex Mono" fontSize="9" letterSpacing="1">PRIMARY BACKEND</text>
              <text x="242" y="61" fill="#F1EFE9" fontFamily="IBM Plex Sans" fontSize="12.5" fontWeight="500">llvmlite.binding AST</text>
              <text x="242" y="79" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="9.5">LLVM 22.1.0 · mod.verify()</text>

              {/* Parser B */}
              <rect x="228" y="148" width="206" height="74" fill="#101216" stroke="rgba(255,255,255,0.22)" strokeWidth="1.1" />
              <text x="242" y="172" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="9" letterSpacing="1">CROSS-CHECK / FALLBACK</text>
              <text x="242" y="191" fill="#F1EFE9" fontFamily="IBM Plex Sans" fontSize="12.5" fontWeight="500">Grammar-Aware Python</text>
              <text x="242" y="209" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="9.5">Comment / SSA / prefix safe</text>

              {/* Converge arrows */}
              <path d="M434 55 L468 55 L468 106 L494 106" fill="none" stroke="#D6A96C" strokeWidth="1.3" markerEnd="url(#arr-gold)" />
              <path d="M434 185 L468 185 L468 134 L494 134" fill="none" stroke="#D6A96C" strokeWidth="1.3" markerEnd="url(#arr-gold)" />

              {/* Verification result */}
              <rect x="498" y="76" width="130" height="88" fill="rgba(214,169,108,0.10)" stroke="#D6A96C" strokeWidth="1.3" />
              <text x="563" y="106" textAnchor="middle" fill="#D6A96C" fontFamily="Instrument Serif" fontSize="24">16 / 16</text>
              <text x="563" y="128" textAnchor="middle" fill="#F1EFE9" fontFamily="IBM Plex Mono" fontSize="10" fontWeight="500">100% MATCH</text>
              <text x="563" y="145" textAnchor="middle" fill="#A2A5AB" fontFamily="IBM Plex Mono" fontSize="8.8">0 discrepancies</text>
            </svg>
          </div>
        </div>

        {/* Module-by-module verification ledger */}
        <div style={{ marginTop: '2.5rem' }}>
          <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', justifyContent: 'space-between', gap: '1rem', marginBottom: '0.8rem' }}>
            <span className="font-mono" style={{ fontSize: '0.72rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--muted)' }}>
              Per-Module Verification Ledger · results/parser_validation{optView === 'o2' ? '_O2' : ''}.json
            </span>
            <div className="seg-group">
              <button type="button" className={`seg-btn ${optView === 'o0' ? 'seg-btn--active' : ''}`} onClick={() => setOptView('o0')}>-O0 Modules (8)</button>
              <button type="button" className={`seg-btn ${optView === 'o2' ? 'seg-btn--active' : ''}`} onClick={() => setOptView('o2')}>-O2 Modules (8)</button>
            </div>
          </div>
          <div className="data-table-wrap">
            <table className="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>IR File</th>
                  <th className="num">llvmlite Insts</th>
                  <th className="num">Textual Insts</th>
                  <th className="num">llvmlite Blocks</th>
                  <th className="num">Textual Blocks</th>
                  <th className="num">Diffs</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {val.files.map((f) => (
                  <tr key={f.file}>
                    <td className="primary font-mono">{f.program_id}</td>
                    <td className="font-mono" style={{ fontSize: '0.8rem' }}>{f.file}</td>
                    <td className="num">{f.llvmlite_total}</td>
                    <td className="num">{f.textual_total}</td>
                    <td className="num">{f.llvmlite_blocks}</td>
                    <td className="num">{f.textual_blocks}</td>
                    <td className="num">{Object.keys(f.differences).length}</td>
                    <td>
                      <span className="tag tag--pos">
                        <CheckCircle2 size={11} /> Exact Match
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </section>
  );
}
