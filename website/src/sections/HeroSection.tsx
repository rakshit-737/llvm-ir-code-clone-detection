import { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowDown, ArrowUpRight, Pause, Play } from 'lucide-react';
import { projectData, REPO_URL } from '../data';

interface HeroCase {
  id: string;
  label: string;
  tag: string;
  pairKey: string;
  cA: string;
  cB: string;
  irA: string;
  irB: string;
  sig: string;
  verdict: 'CLONE' | 'NON-CLONE';
  cosSem: string;
  cosRaw: string;
}

const HERO_CASES: HeroCase[] = [
  {
    id: 'p1p2',
    label: 'P1 / P2',
    tag: 'Type-1 · Formatting',
    pairKey: 'Pair_1',
    cA: 'int add_numbers(int a, int b) {\n  int sum = a + b;\n  return sum;\n}',
    cB: 'int add_numbers( int a , int b )\n{\n  int sum = a + b ;\n  return sum ;\n}',
    irA: '%add = add nsw i32 %0, %1\nret i32 %2',
    irB: '%add = add nsw i32 %0, %1\nret i32 %2',
    sig: 'add=1  sub=0  mul=0  icmp=0  br=0',
    verdict: 'CLONE',
    cosSem: '1.000',
    cosRaw: '1.000',
  },
  {
    id: 'p3p4',
    label: 'P3 / P4',
    tag: 'Type-2 · Renamed',
    pairKey: 'Pair_2',
    cA: 'int multiply_values(int factor_a, int factor_b) {\n  int product = factor_a * factor_b;\n  return product;\n}',
    cB: 'int compute_product(int lhs, int rhs)\n{\n  int total_prod;\n  total_prod = rhs * lhs;\n  return total_prod;\n}',
    irA: '%mul = mul nsw i32 %0, %1\nret i32 %2',
    irB: '%mul = mul nsw i32 %0, %1\nret i32 %2',
    sig: 'add=0  sub=0  mul=1  icmp=0  br=0',
    verdict: 'CLONE',
    cosSem: '1.000',
    cosRaw: '1.000',
  },
  {
    id: 'p7p8',
    label: 'P7 / P8',
    tag: 'Type-3 · Control Flow',
    pairKey: 'Pair_4',
    cA: 'if (first_val > second_val)\n  max_val = first_val;\nelse\n  max_val = second_val;',
    cB: 'int best = num_a;\nif (num_b > best)\n  best = num_b;\nreturn best;',
    irA: '%cmp = icmp sgt i32 %0, %1\nbr i1 %cmp, %if.then, %if.else   ; 4 BB',
    irB: '%cmp = icmp sgt i32 %0, %1\nbr i1 %cmp, %if.then, %if.end    ; 3 BB',
    sig: 'icmp=1  br=3 vs 2  M=2 both',
    verdict: 'CLONE',
    cosSem: '0.990',
    cosRaw: '0.997',
  },
  {
    id: 'p1p3',
    label: 'P1 / P3',
    tag: 'Non-Clone · Add vs Mul',
    pairKey: 'Pair_5',
    cA: 'int add_numbers(int first_value, int second_value) {\n  int sum = first_value + second_value;\n  return sum;\n}',
    cB: 'int multiply_values(int factor_a, int factor_b) {\n  int product = factor_a * factor_b;\n  return product;\n}',
    irA: '%add = add nsw i32 %0, %1\nret i32 %2',
    irB: '%mul = mul nsw i32 %0, %1\nret i32 %2',
    sig: 'add=1 vs mul=1  (raw cos 0.993!)',
    verdict: 'NON-CLONE',
    cosSem: '0.000',
    cosRaw: '0.993',
  },
];

export function HeroSection() {
  const [idx, setIdx] = useState(0);
  const [playing, setPlaying] = useState(true);

  useEffect(() => {
    const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if (prefersReduced) {
      setPlaying(false);
      return;
    }
    if (!playing) return;
    const t = window.setInterval(() => setIdx((n) => (n + 1) % HERO_CASES.length), 4800);
    return () => window.clearInterval(t);
  }, [playing]);

  const active = HERO_CASES[idx];
  const pairRec = projectData.pairs.o0.find((p) => p.pair_id === active.pairKey);

  return (
    <section
      id="top"
      style={{
        paddingBlock: 'clamp(3.25rem, 6.5vw, 5.75rem)',
        position: 'relative',
      }}
    >
      <div className="container">
        <div className="hero-grid">
          {/* Left editorial column */}
          <div>
            <div className="eyebrow" style={{ marginBottom: '1.35rem' }}>
              Compiler Design &nbsp;/&nbsp; Machine Learning &nbsp;/&nbsp; Static Analysis
            </div>
            <h1
              className="font-display"
              style={{
                fontSize: 'clamp(2.9rem, 5.8vw, 5.1rem)',
                lineHeight: 0.97,
                margin: '0 0 1.45rem',
                color: 'var(--text)',
                maxWidth: '12ch',
              }}
            >
              Understanding Code <em style={{ fontStyle: 'italic', color: 'var(--accent)' }}>Beyond</em> Its Syntax.
            </h1>
            <p className="prose-p" style={{ fontSize: '1.08rem', maxWidth: '50ch', marginBottom: '1.1rem' }}>
              A compiler-intermediate representation approach to detecting source-code clones through{' '}
              <strong>LLVM instruction semantics</strong>, <strong>control-flow structure</strong>, and{' '}
              <strong>leakage-free machine learning</strong>.
            </p>
            <p className="prose-p" style={{ fontSize: '0.94rem', color: 'var(--muted)', maxWidth: '52ch', marginBottom: '2rem' }}>
              Two programs can implement identical behavior while looking unrelated in a code editor. By lowering C11
              programs with Clang 22.1.8, surface formatting and naming vanish—leaving structure and semantics explicit.
            </p>

            {/* Hairline discipline anchors (no SaaS pills) */}
            <div
              style={{
                display: 'flex',
                flexWrap: 'wrap',
                alignItems: 'center',
                gap: '0.4rem 0.68rem',
                fontFamily: 'var(--font-mono)',
                fontSize: '0.64rem',
                letterSpacing: '0.075em',
                textTransform: 'uppercase',
                color: 'var(--tech)',
                paddingBlock: '0.82rem',
                borderTop: '1px solid var(--border)',
                borderBottom: '1px solid var(--border)',
                marginBottom: '2rem',
              }}
            >
              <span>LLVM IR</span>
              <span style={{ color: 'var(--muted)' }}>·</span>
              <span>Control Flow Graphs</span>
              <span style={{ color: 'var(--muted)' }}>·</span>
              <span>Feature Engineering</span>
              <span style={{ color: 'var(--muted)' }}>·</span>
              <span>Machine Learning</span>
            </div>

            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.85rem' }}>
              <a href="#problem" className="btn btn--primary">
                Explore the Research <ArrowDown size={14} />
              </a>
              <a href={REPO_URL} target="_blank" rel="noreferrer" className="btn btn--ghost">
                View Source Code <ArrowUpRight size={14} />
              </a>
            </div>
          </div>

          {/* Right interactive transformation plate */}
          <div
            aria-label="Interactive C to LLVM IR clone transformation"
            style={{
              border: '1px solid var(--border-strong)',
              background: 'var(--bg-2)',
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            {/* Header bar */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
                gap: '0.75rem',
                padding: '0.7rem 1rem',
                borderBottom: '1px solid var(--border)',
                background: 'rgba(255,255,255,0.02)',
              }}
            >
              <span className="font-mono" style={{ fontSize: '0.68rem', letterSpacing: '0.12em', color: 'var(--muted)', textTransform: 'uppercase' }}>
                Fig. 0 — Live IR Convergence
              </span>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                {HERO_CASES.map((c, i) => (
                  <button
                    key={c.id}
                    type="button"
                    onClick={() => {
                      setIdx(i);
                      setPlaying(false);
                    }}
                    className="font-mono"
                    style={{
                      background: i === idx ? 'var(--accent-dim)' : 'transparent',
                      border: `1px solid ${i === idx ? 'var(--accent-line)' : 'var(--border)'}`,
                      color: i === idx ? 'var(--accent)' : 'var(--muted)',
                      fontSize: '0.66rem',
                      padding: '0.2rem 0.45rem',
                    }}
                  >
                    {c.label}
                  </button>
                ))}
                <button
                  type="button"
                  onClick={() => setPlaying((p) => !p)}
                  aria-label={playing ? 'Pause cycle' : 'Resume cycle'}
                  style={{
                    background: 'transparent',
                    border: '1px solid var(--border)',
                    color: 'var(--muted)',
                    padding: '0.22rem 0.35rem',
                    display: 'inline-flex',
                  }}
                >
                  {playing ? <Pause size={11} /> : <Play size={11} />}
                </button>
              </div>
            </div>

            {/* Animated content */}
            <AnimatePresence mode="wait">
              <motion.div
                key={active.id}
                initial={{ opacity: 0, y: 8 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -6 }}
                transition={{ duration: 0.28, ease: [0.22, 1, 0.36, 1] }}
                style={{ padding: '1.15rem 1.2rem', display: 'flex', flexDirection: 'column', gap: '0.9rem' }}
              >
                {/* Stage 1: Divergent C sources */}
                <div>
                  <div className="font-mono" style={{ fontSize: '0.64rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'var(--muted)', marginBottom: '0.45rem' }}>
                    01 · Source C11 ({active.tag})
                  </div>
                  <div className="hero-pair-split">
                    <pre className="hero-mini-code">{active.cA}</pre>
                    <pre className="hero-mini-code">{active.cB}</pre>
                  </div>
                </div>

                {/* Flow connector */}
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
                  <div style={{ flex: 1, height: 1, background: 'var(--border)' }} />
                  <span className="font-mono" style={{ fontSize: '0.65rem', letterSpacing: '0.1em', color: 'var(--tech)', textTransform: 'uppercase' }}>
                    clang -S -emit-llvm -O0 ↓
                  </span>
                  <div style={{ flex: 1, height: 1, background: 'var(--border)' }} />
                </div>

                {/* Stage 2: Emitted LLVM IR */}
                <div>
                  <div className="font-mono" style={{ fontSize: '0.64rem', letterSpacing: '0.12em', textTransform: 'uppercase', color: 'var(--muted)', marginBottom: '0.45rem' }}>
                    02 · Lowered LLVM IR Core
                  </div>
                  <div className="hero-pair-split">
                    <pre className="hero-mini-code hero-mini-code--ir">{active.irA}</pre>
                    <pre className="hero-mini-code hero-mini-code--ir">{active.irB}</pre>
                  </div>
                </div>

                {/* Stage 3: Feature & Verdict bar */}
                <div
                  style={{
                    borderTop: '1px solid var(--border)',
                    paddingTop: '0.85rem',
                    display: 'grid',
                    gridTemplateColumns: 'minmax(0, 1fr) auto',
                    gap: '0.75rem',
                    alignItems: 'center',
                  }}
                >
                  <div>
                    <div className="font-mono" style={{ fontSize: '0.63rem', letterSpacing: '0.11em', color: 'var(--muted)', textTransform: 'uppercase' }}>
                      03 · Extracted Signature
                    </div>
                    <div className="font-mono" style={{ fontSize: '0.74rem', color: 'var(--text)', marginTop: '0.2rem' }}>
                      {active.sig}
                    </div>
                    <div className="font-mono" style={{ fontSize: '0.68rem', color: 'var(--text-2)', marginTop: '0.2rem' }}>
                      sem. cos{' '}
                      <strong style={{ color: active.verdict === 'CLONE' ? 'var(--accent)' : 'var(--neg)' }}>
                        {pairRec ? pairRec.cosine_sim_semantic.toFixed(3) : active.cosSem}
                      </strong>
                      {'  ·  '}
                      raw cos <span>{pairRec ? pairRec.cosine_sim_instructions.toFixed(3) : active.cosRaw}</span>
                    </div>
                  </div>
                  <div
                    className="font-mono"
                    style={{
                      padding: '0.42rem 0.72rem',
                      border: `1px solid ${active.verdict === 'CLONE' ? 'var(--accent-line)' : 'rgba(201,122,126,0.45)'}`,
                      background: active.verdict === 'CLONE' ? 'var(--accent-dim)' : 'var(--neg-dim)',
                      color: active.verdict === 'CLONE' ? 'var(--accent)' : 'var(--neg)',
                      fontSize: '0.7rem',
                      letterSpacing: '0.1em',
                      fontWeight: 600,
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {active.verdict === 'CLONE' ? 'CLONE · y=1' : 'NON-CLONE · y=0'}
                  </div>
                </div>
              </motion.div>
            </AnimatePresence>
          </div>
        </div>
      </div>

      <style>{`
        .hero-grid {
          display: grid;
          grid-template-columns: minmax(0, 6fr) minmax(0, 6fr);
          gap: clamp(2.2rem, 4.5vw, 4.5rem);
          align-items: center;
        }
        .hero-pair-split {
          display: grid;
          grid-template-columns: repeat(2, minmax(0, 1fr));
          gap: 0.6rem;
        }
        .hero-mini-code {
          margin: 0;
          padding: 0.62rem 0.72rem;
          background: #0A0B0E;
          border: 1px solid var(--border-subtle);
          font-family: var(--font-mono);
          font-size: 0.67rem;
          line-height: 1.5;
          color: #C7CCD4;
          overflow-x: auto;
        }
        .hero-mini-code--ir {
          border-color: rgba(142, 166, 184, 0.24);
          color: #B6CFE0;
        }
        @media (max-width: 1020px) {
          .hero-grid { grid-template-columns: minmax(0, 1fr); }
        }
        @media (max-width: 560px) {
          .hero-pair-split { grid-template-columns: minmax(0, 1fr); }
        }
      `}</style>
    </section>
  );
}
