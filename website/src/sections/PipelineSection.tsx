import { useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { projectData, REPO_BLOB, REPO_URL } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

interface StageDef {
  num: string;
  title: string;
  module: string;
  input: string;
  output: string;
  summary: string;
  detail: string;
  snippetKey: keyof typeof projectData.pipelineSnippets;
  snippetLang: 'python';
  example: string;
}

const STAGES: StageDef[] = [
  {
    num: '01', title: 'C11 Source Programs', module: 'c_programs/',
    input: 'Human-written .c files', output: '8 independent C11 programs (P1–P8)',
    summary: 'Standalone benchmark programs covering Type-1, Type-2, Type-3 clones, and non-clones.',
    detail: 'Each program contains one dedicated core computation function and a minimal main() driver with zero extra arithmetic, comparisons, or branches. All 4 positive pairs were runtime-verified across 11 integer test inputs.',
    snippetKey: 'main', snippetLang: 'python', example: 'P1_addition.c .. P8_maximum.c — compiled cleanly with -std=c11 -Wall -Wextra -Werror',
  },
  {
    num: '02', title: 'Clang Compilation', module: 'generate_ir.py',
    input: 'c_programs/*.c', output: 'Clang AST -> LLVM IR lowering invocation',
    summary: 'Discovers C files via natural sorting and locates Clang on PATH without hardcoded paths.',
    detail: 'Captures platform, Python version, and Clang 22.1.8 version metadata into results/ir_generation_metadata.json. Gracefully records per-file timeouts or compilation errors.',
    snippetKey: 'generate_ir', snippetLang: 'python', example: 'clang -std=c11 -S -emit-llvm -O0 -Xclang -disable-O0-optnone -fno-discard-value-names',
  },
  {
    num: '03', title: 'LLVM IR Generation', module: 'generate_ir.py',
    input: 'Compiled .ll textual modules', output: 'llvm_ir/*.ll (-O0) & optimized_O2/*.ll (-O2)',
    summary: 'Verifies every emitted .ll file is non-empty and passes LLVM IR verification.',
    detail: 'Uses clang -x ir -S -emit-llvm -Wno-override-module <file.ll> -o os.devnull (cross-platform Linux /dev/null and Windows NUL) because -fsyntax-only only applies to C ASTs.',
    snippetKey: 'generate_ir', snippetLang: 'python', example: '8/8 -O0 modules & 8/8 -O2 modules verified (syntax_valid = true)',
  },
  {
    num: '04', title: 'Dual LLVM IR Parsing', module: 'ir_parser.py',
    input: 'llvm_ir/*.ll', output: 'Structured IRModule / IRFunction / IRBasicBlock AST',
    summary: 'Pairs llvmlite.binding (LLVM 22.1.0) AST parsing with a grammar-aware Python parser.',
    detail: 'Eliminates substring bugs (like matching @add_numbers as an add opcode). Strips comments respecting quoted strings, ignores metadata/attributes, and extracts terminator label targets for CFG construction.',
    snippetKey: 'ir_parser', snippetLang: 'python', example: '16/16 modules cross-checked — 100% exact opcode & basic-block agreement',
  },
  {
    num: '05', title: 'Instruction Feature Extraction', module: 'instruction_features.py',
    input: 'Parsed IRModule objects', output: 'instruction_features.csv (8 × 44)',
    summary: 'Counts 10 required core opcodes + 17 extended opcodes and computes normalized frequencies.',
    detail: 'Enforces the sanity invariant tracked_opcodes + other_instructions == total_instructions. Also exports per-function breakdowns distinguishing core functions from main() boilerplate.',
    snippetKey: 'instruction_features', snippetLang: 'python', example: 'P7: add=0, sub=0, mul=0, icmp=1, br=3, load=8, store=8, alloca=7, ret=2, call=2 (total=31)',
  },
  {
    num: '06', title: 'Control Flow Graph Analysis', module: 'cfg_features.py',
    input: 'Parsed IRFunction basic blocks & terminators', output: 'cfg_features.csv (8 × 18) + cfg_graphs/*.json',
    summary: 'Builds directed NetworkX DiGraphs and extracts 16 topological & complexity metrics.',
    detail: 'Asserts every node out-degree matches unique valid terminator targets and validates the directed handshaking lemma (Σ in-degree = Σ out-degree = |E|). Computes density and McCabe complexity M = E − N + 2P.',
    snippetKey: 'cfg_features', snippetLang: 'python', example: 'P7 core: 4 BB, 4 edges, density=0.333, M=2 | P8 core: 3 BB, 3 edges, density=0.500, M=2',
  },
  {
    num: '07', title: 'Hybrid Feature Construction', module: 'combine_features.py',
    input: 'instruction_features.csv + cfg_features.csv', output: 'hybrid_features.csv (8 × 66)',
    summary: 'Validated one-to-one merge removing duplicates, asserting zero NaNs and numeric dtypes.',
    detail: 'Adds interpretable category counts/ratios (arithmetic_ratio, memory_ratio, control_ratio) and writes a descriptive min-max table mapping constant columns safely to 0.0. ML models never train on globally scaled data.',
    snippetKey: 'combine_features', snippetLang: 'python', example: 'Inner merge on program_id — 8 rows × 66 numeric/meta cols, 0 missing values',
  },
  {
    num: '08', title: 'Pairwise Similarity Computation', module: 'create_pairs.py',
    input: 'hybrid_features.csv + config.json DA1 pairs', output: 'clone_pairs.csv (8 × 51)',
    summary: 'Computes cosine, Jaccard, Euclidean, Manhattan, normalized diffs, and CFG similarity.',
    detail: 'Generates the exact 8 DA1 pairs as the primary benchmark and stores all C(8,2) = 28 unordered pairs separately in results/all_28_pairs_diagnostic.csv without mixing them.',
    snippetKey: 'create_pairs', snippetLang: 'python', example: 'P1–P3: raw cos 0.993 vs sem cos 0.000 | P5–P6: raw cos 0.992 vs sem cos 1.000',
  },
  {
    num: '09', title: 'Machine Learning Classification', module: 'train_model.py',
    input: 'clone_pairs.csv', output: 'model_comparison.csv + models/*.joblib',
    summary: 'Trains 7 classifiers inside Pipeline([StandardScaler, clf]) with seed=42.',
    detail: 'Runs LOOCV (N=8), Program-Disjoint 4-Fold holdout (zero shared programs between train & test), Instruction/CFG/Hybrid ablation, All-28 diagnostic, and -O2 evaluation. Reports Wilson 95% CIs.',
    snippetKey: 'train_model', snippetLang: 'python', example: 'LogReg, Decision Tree, Random Forest, SVM (RBF & Linear), KNN (k=3), Gradient Boosting',
  },
  {
    num: '10', title: 'Evaluation & Visualization', module: 'visualize_results.py',
    input: 'All CSV & JSON outputs', output: 'model_performance.png + 12 figures in results/figures/',
    summary: 'Generates 300-DPI Matplotlib/Seaborn figures straight from real experiment files.',
    detail: 'Zero hardcoded or fabricated values. Exports confusion matrices, exploratory ROC curves, ablation comparisons, correlation heatmaps, -O0 vs -O2 charts, and extended benchmark summaries.',
    snippetKey: 'visualize_results', snippetLang: 'python', example: '13 PNG figures + results/experiment_summary.md + SHA-256 verified idempotency',
  },
];

export function PipelineSection() {
  const [activeIdx, setActiveIdx] = useState(3); // Open Dual Parser by default for technical intrigue
  const st = STAGES[activeIdx];
  const fileHref = st.module.endsWith('/') ? `${REPO_URL}/tree/main/${st.module}` : `${REPO_BLOB}/${st.module}`;

  return (
    <section id="pipeline" className="band band--alt">
      <div className="container">
        <SectionHeader
          index="02"
          label="How the System Works"
          title={<>A ten-stage <em>compiler-to-classifier</em> pipeline.</>}
          lead="Select any stage below to inspect its exact Python module, input/output contracts, technical role, and a live excerpt from the repository."
        />

        <div className="pipe-layout">
          {/* Left rail */}
          <div role="tablist" aria-label="Pipeline stages" className="pipe-rail">
            {STAGES.map((stage, i) => {
              const active = i === activeIdx;
              return (
                <button
                  key={stage.num}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setActiveIdx(i)}
                  className={`pipe-step ${active ? 'pipe-step--active' : ''}`}
                >
                  <span className="font-mono pipe-step__num">{stage.num}</span>
                  <span className="pipe-step__body">
                    <span className="pipe-step__title">{stage.title}</span>
                    <span className="font-mono pipe-step__mod">{stage.module}</span>
                  </span>
                </button>
              );
            })}
          </div>

          {/* Right detail sheet */}
          <div
            role="tabpanel"
            style={{
              border: '1px solid var(--border-strong)',
              background: 'var(--bg)',
              padding: 'clamp(1.3rem, 2.6vw, 2rem)',
            }}
          >
            <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', gap: '1rem', alignItems: 'baseline', borderBottom: '1px solid var(--border)', paddingBottom: '1rem', marginBottom: '1.25rem' }}>
              <div>
                <div className="eyebrow" style={{ marginBottom: '0.4rem' }}>Stage {st.num} of 10</div>
                <h3 className="font-display" style={{ fontSize: 'clamp(1.65rem, 2.6vw, 2.15rem)', margin: 0, color: 'var(--text)' }}>
                  {st.title}
                </h3>
              </div>
              <a
                href={fileHref}
                target="_blank"
                rel="noreferrer"
                className="font-mono"
                style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem', fontSize: '0.75rem', color: 'var(--accent)' }}
              >
                {st.module} <ArrowUpRight size={13} />
              </a>
            </div>

            <div className="split-2" style={{ gap: '1rem', marginBottom: '1.25rem' }}>
              <div style={{ borderTop: '1px solid var(--border)', paddingTop: '0.6rem' }}>
                <div className="font-mono" style={{ fontSize: '0.65rem', letterSpacing: '0.12em', color: 'var(--muted)', textTransform: 'uppercase' }}>Input</div>
                <div style={{ fontSize: '0.86rem', color: 'var(--text)', marginTop: '0.2rem' }}>{st.input}</div>
              </div>
              <div style={{ borderTop: '1px solid var(--border)', paddingTop: '0.6rem' }}>
                <div className="font-mono" style={{ fontSize: '0.65rem', letterSpacing: '0.12em', color: 'var(--muted)', textTransform: 'uppercase' }}>Output</div>
                <div style={{ fontSize: '0.86rem', color: 'var(--tech)', marginTop: '0.2rem' }}>{st.output}</div>
              </div>
            </div>

            <p className="prose-p" style={{ marginBottom: '0.65rem', color: 'var(--text)' }}>{st.summary}</p>
            <p className="prose-p" style={{ fontSize: '0.9rem', marginBottom: '1rem' }}>{st.detail}</p>

            <div className="note-rule note-rule--tech" style={{ marginBottom: '1.25rem', fontSize: '0.82rem', fontFamily: 'var(--font-mono)' }}>
              <span style={{ color: 'var(--muted)' }}>EXAMPLE · </span>{st.example}
            </div>

            <CodeBlock
              code={projectData.pipelineSnippets[st.snippetKey]}
              lang={st.snippetLang}
              title={`Repository excerpt — ${st.module === 'c_programs/' ? 'main.py' : st.module}`}
              meta="actual source"
              maxHeight={260}
            />
          </div>
        </div>
      </div>

      <style>{`
        .pipe-layout {
          display: grid;
          grid-template-columns: minmax(0, 320px) minmax(0, 1fr);
          gap: 1.5rem;
          align-items: start;
        }
        .pipe-rail {
          display: flex;
          flex-direction: column;
          border-top: 1px solid var(--border);
        }
        .pipe-step {
          display: flex;
          align-items: flex-start;
          gap: 0.9rem;
          text-align: left;
          background: transparent;
          border: none;
          border-bottom: 1px solid var(--border-subtle);
          border-left: 2px solid transparent;
          padding: 0.78rem 0.9rem;
          transition: background 150ms, border-color 150ms;
        }
        .pipe-step:hover {
          background: rgba(255,255,255,0.025);
        }
        .pipe-step--active {
          background: var(--accent-dim);
          border-left-color: var(--accent);
        }
        .pipe-step__num {
          font-size: 0.72rem;
          color: var(--muted);
          padding-top: 0.14rem;
        }
        .pipe-step--active .pipe-step__num {
          color: var(--accent);
        }
        .pipe-step__body {
          display: flex;
          flex-direction: column;
          gap: 0.12rem;
        }
        .pipe-step__title {
          font-size: 0.88rem;
          color: var(--text-2);
          font-weight: 500;
        }
        .pipe-step--active .pipe-step__title {
          color: var(--text);
        }
        .pipe-step__mod {
          font-size: 0.67rem;
          color: var(--muted);
        }
        @media (max-width: 960px) {
          .pipe-layout { grid-template-columns: minmax(0, 1fr); }
          .pipe-rail {
            flex-direction: row;
            overflow-x: auto;
            border-top: none;
            border-bottom: 1px solid var(--border);
            padding-bottom: 0.25rem;
          }
          .pipe-step {
            flex: 0 0 auto;
            border-bottom: none;
            border-left: none;
            border-bottom: 2px solid transparent;
          }
          .pipe-step--active {
            border-left-color: transparent;
            border-bottom-color: var(--accent);
          }
        }
      `}</style>
    </section>
  );
}
