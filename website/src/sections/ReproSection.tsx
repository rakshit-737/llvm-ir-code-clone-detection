import { useState } from 'react';
import { ArrowUpRight } from 'lucide-react';
import { REPO_BLOB, REPO_URL } from '../data';
import { SectionHeader } from '../components/SectionHeader';
import { CodeBlock } from '../components/CodeBlock';

const TREE_ITEMS: [string, string, string][] = [
  ['c_programs/', 'P1_addition.c .. P8_maximum.c', `${REPO_URL}/tree/main/c_programs`],
  ['llvm_ir/', 'Clang -O0 primary .ll modules', `${REPO_URL}/tree/main/llvm_ir`],
  ['llvm_ir/optimized_O2/', 'Clang -O2 optimized .ll modules', `${REPO_URL}/tree/main/llvm_ir/optimized_O2`],
  ['ir_parser.py', 'Dual llvmlite + textual parser', `${REPO_BLOB}/ir_parser.py`],
  ['generate_ir.py', 'Clang compilation & verifier', `${REPO_BLOB}/generate_ir.py`],
  ['instruction_features.py', '27 opcodes & normalized freqs', `${REPO_BLOB}/instruction_features.py`],
  ['cfg_features.py', 'NetworkX CFG builder & metrics', `${REPO_BLOB}/cfg_features.py`],
  ['combine_features.py', 'Validated hybrid CSV merger', `${REPO_BLOB}/combine_features.py`],
  ['create_pairs.py', 'Pairwise similarity engine', `${REPO_BLOB}/create_pairs.py`],
  ['train_model.py', '7 classifiers, LOOCV & disjoint', `${REPO_BLOB}/train_model.py`],
  ['visualize_results.py', '300-DPI Matplotlib/Seaborn suite', `${REPO_BLOB}/visualize_results.py`],
  ['main.py', 'Single-command orchestrator', `${REPO_BLOB}/main.py`],
  ['experiments/', 'Isolated 24-program synthetic set', `${REPO_URL}/tree/main/experiments`],
  ['results/VERIFICATION_REPORT.md', 'Full QA & SHA-256 audit log', `${REPO_BLOB}/results/VERIFICATION_REPORT.md`],
];

export function ReproSection() {
  const [os, setOs] = useState<'linux' | 'windows'>('linux');

  const installCmd =
    os === 'linux'
      ? `# Install Clang / LLVM\nsudo dnf install clang          # Fedora\nsudo apt install -y clang       # Ubuntu / Debian\n\n# Clone & set up isolated Python 3.12 environment\ngit clone ${REPO_URL}.git\ncd llvm-ir-code-clone-detection\npython3.12 -m venv .venv && source .venv/bin/activate\npip install -r requirements.txt`
      : `# Install Clang / LLVM (PowerShell)\nwinget install LLVM.LLVM\n\n# Clone & set up isolated Python 3.12 environment\ngit clone ${REPO_URL}.git\ncd llvm-ir-code-clone-detection\npy -3.12 -m venv .venv\n.\\.venv\\Scripts\\Activate.ps1\npip install -r requirements.txt`;

  return (
    <section id="reproduce" className="band">
      <div className="container">
        <SectionHeader
          index="13"
          label="Reproducibility"
          title={<>Run the entire pipeline in <em>one command</em>.</>}
          lead="All stochastic steps use fixed random seed 42 in config.json. Consecutive runs overwrite outputs cleanly and produced byte-identical SHA-256 checksums across all five primary CSVs."
        />

        <div className="split-asymmetric" style={{ gridTemplateColumns: 'minmax(0, 7fr) minmax(0, 5fr)', gap: '2rem' }}>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '1.15rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: '0.75rem' }}>
              <span className="font-mono" style={{ fontSize: '0.72rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--muted)' }}>
                Step 1 · Environment Setup
              </span>
              <div className="seg-group">
                <button type="button" className={`seg-btn ${os === 'linux' ? 'seg-btn--active' : ''}`} onClick={() => setOs('linux')}>Linux</button>
                <button type="button" className={`seg-btn ${os === 'windows' ? 'seg-btn--active' : ''}`} onClick={() => setOs('windows')}>Windows</button>
              </div>
            </div>
            <CodeBlock code={installCmd} lang="bash" title={os === 'linux' ? 'Bash (Fedora / Ubuntu)' : 'PowerShell (Windows)'} copyable />

            <div className="font-mono" style={{ fontSize: '0.72rem', letterSpacing: '0.1em', textTransform: 'uppercase', color: 'var(--muted)', marginTop: '0.3rem' }}>
              Step 2 · Execute Pipeline
            </div>
            <CodeBlock
              code="python main.py --all"
              lang="bash"
              title="Primary DA1 Pipeline + -O2 Study"
              meta="seed = 42 · ~15–20s"
              copyable
            />
            <CodeBlock
              code="python main.py --all --extended"
              lang="bash"
              title="Include Isolated 24-Program Synthetic Benchmark"
              meta="276 unordered pairs"
              copyable
            />

            <div className="note-rule note-rule--tech" style={{ fontSize: '0.84rem' }}>
              <strong>Determinism verified:</strong> Re-running <code>python main.py --all</code> back-to-back matched
              SHA-256 hashes identically on <code>instruction_features.csv</code>, <code>cfg_features.csv</code>,{' '}
              <code>hybrid_features.csv</code>, <code>clone_pairs.csv</code>, and <code>model_comparison.csv</code>.
            </div>
          </div>

          {/* Linked repository structure */}
          <div style={{ border: '1px solid var(--border)', background: 'var(--bg-2)', padding: '1.25rem' }}>
            <div className="font-mono" style={{ fontSize: '0.7rem', letterSpacing: '0.1em', color: 'var(--muted)', textTransform: 'uppercase', marginBottom: '0.9rem' }}>
              Repository Map · Direct Source Links
            </div>
            <div style={{ display: 'flex', flexDirection: 'column' }}>
              {TREE_ITEMS.map(([name, desc, href]) => (
                <a
                  key={name}
                  href={href}
                  target="_blank"
                  rel="noreferrer"
                  style={{
                    display: 'grid',
                    gridTemplateColumns: 'minmax(0, 1.15fr) minmax(0, 1fr) 16px',
                    alignItems: 'center',
                    gap: '0.6rem',
                    padding: '0.5rem 0',
                    borderBottom: '1px solid var(--border-subtle)',
                    fontSize: '0.8rem',
                    transition: 'color 140ms',
                  }}
                  onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--accent)')}
                  onMouseLeave={(e) => (e.currentTarget.style.color = 'inherit')}
                >
                  <span className="font-mono" style={{ color: 'var(--tech)', fontSize: '0.74rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{name}</span>
                  <span style={{ color: 'var(--muted)', fontSize: '0.75rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{desc}</span>
                  <ArrowUpRight size={12} style={{ color: 'var(--muted)' }} />
                </a>
              ))}
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
