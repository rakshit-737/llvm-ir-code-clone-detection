import { useEffect, useState } from 'react';
import { ArrowUpRight, Menu, X } from 'lucide-react';
import { REPO_URL, REPORT_URL } from '../data';

const NAV_LINKS = [
  { href: '#problem', label: 'Problem' },
  { href: '#pipeline', label: 'Pipeline' },
  { href: '#llvm-ir', label: 'LLVM IR' },
  { href: '#cfg', label: 'CFG' },
  { href: '#boilerplate', label: 'Finding' },
  { href: '#ml', label: 'ML Eval' },
  { href: '#optimization', label: '-O0 / -O2' },
  { href: '#reproduce', label: 'Reproduce' },
];

export function Navbar() {
  const [progress, setProgress] = useState(0);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const onScroll = () => {
      const h = document.documentElement;
      const max = h.scrollHeight - h.clientHeight;
      setProgress(max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0);
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    return () => window.removeEventListener('scroll', onScroll);
  }, []);

  return (
    <header
      style={{
        position: 'sticky',
        top: 0,
        zIndex: 50,
        height: 'var(--nav-h)',
        background: 'rgba(9, 10, 12, 0.88)',
        backdropFilter: 'blur(12px)',
        borderBottom: '1px solid var(--border)',
      }}
    >
      <div
        className="container"
        style={{
          height: '100%',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          gap: '1rem',
        }}
      >
        <a
          href="#top"
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: '0.65rem',
            fontFamily: 'var(--font-mono)',
            fontSize: '0.78rem',
            letterSpacing: '0.08em',
            color: 'var(--text)',
            whiteSpace: 'nowrap',
          }}
        >
          <svg width="20" height="20" viewBox="0 0 64 64" fill="none" aria-hidden="true">
            <path d="M32 10L52 32L32 54L12 32L32 10Z" stroke="#D6A96C" strokeWidth="3.2" />
            <circle cx="32" cy="10" r="4.5" fill="#F1EFE9" />
            <circle cx="32" cy="54" r="4.5" fill="#D6A96C" />
          </svg>
          <span>
            LLVM<span style={{ color: 'var(--muted)' }}>.clone</span>
          </span>
        </a>

        <nav
          aria-label="Primary navigation"
          className="desktop-nav"
          style={{ display: 'flex', alignItems: 'center', gap: '1.2rem' }}
        >
          {NAV_LINKS.map((item) => (
            <a
              key={item.href}
              href={item.href}
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.7rem',
                letterSpacing: '0.08em',
                textTransform: 'uppercase',
                color: 'var(--text-2)',
                transition: 'color 150ms',
              }}
              onMouseEnter={(e) => (e.currentTarget.style.color = 'var(--accent)')}
              onMouseLeave={(e) => (e.currentTarget.style.color = 'var(--text-2)')}
            >
              {item.label}
            </a>
          ))}
        </nav>

        <div style={{ display: 'flex', alignItems: 'center', gap: '0.85rem' }}>
          <a
            href={REPORT_URL}
            target="_blank"
            rel="noreferrer"
            className="nav-ext"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.25rem',
              fontFamily: 'var(--font-mono)',
              fontSize: '0.7rem',
              letterSpacing: '0.08em',
              textTransform: 'uppercase',
              color: 'var(--muted)',
            }}
          >
            PDF <ArrowUpRight size={12} />
          </a>
          <a
            href={REPO_URL}
            target="_blank"
            rel="noreferrer"
            className="nav-ext"
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '0.25rem',
              fontFamily: 'var(--font-mono)',
              fontSize: '0.7rem',
              letterSpacing: '0.08em',
              textTransform: 'uppercase',
              color: 'var(--accent)',
            }}
          >
            GitHub <ArrowUpRight size={12} />
          </a>
          <button
            type="button"
            className="mobile-menu-btn"
            aria-label={open ? 'Close navigation menu' : 'Open navigation menu'}
            aria-expanded={open}
            onClick={() => setOpen((v) => !v)}
            style={{
              display: 'none',
              background: 'transparent',
              border: '1px solid var(--border)',
              color: 'var(--text)',
              padding: '0.35rem',
            }}
          >
            {open ? <X size={18} /> : <Menu size={18} />}
          </button>
        </div>
      </div>

      {/* Scroll reading hairline */}
      <div
        aria-hidden="true"
        style={{
          position: 'absolute',
          left: 0,
          bottom: -1,
          height: 1.5,
          width: `${progress * 100}%`,
          background: 'var(--accent)',
          transition: 'width 60ms linear',
        }}
      />

      {/* Mobile drawer */}
      {open && (
        <div
          style={{
            position: 'fixed',
            top: 'var(--nav-h)',
            left: 0,
            right: 0,
            background: '#0C0E12',
            borderBottom: '1px solid var(--border-strong)',
            padding: '1.25rem var(--gutter) 1.75rem',
            display: 'flex',
            flexDirection: 'column',
            gap: '0.85rem',
          }}
        >
          {NAV_LINKS.map((item) => (
            <a
              key={item.href}
              href={item.href}
              onClick={() => setOpen(false)}
              style={{
                fontFamily: 'var(--font-mono)',
                fontSize: '0.8rem',
                letterSpacing: '0.1em',
                textTransform: 'uppercase',
                color: 'var(--text-2)',
                paddingBlock: '0.3rem',
                borderBottom: '1px solid var(--border-subtle)',
              }}
            >
              {item.label}
            </a>
          ))}
          <div style={{ display: 'flex', gap: '1rem', paddingTop: '0.5rem' }}>
            <a href={REPORT_URL} target="_blank" rel="noreferrer" className="btn btn--ghost" style={{ flex: 1, justifyContent: 'center' }}>
              Report PDF
            </a>
            <a href={REPO_URL} target="_blank" rel="noreferrer" className="btn btn--primary" style={{ flex: 1, justifyContent: 'center' }}>
              GitHub
            </a>
          </div>
        </div>
      )}

      <style>{`
        @media (max-width: 1020px) {
          .desktop-nav { display: none !important; }
          .nav-ext { display: none !important; }
          .mobile-menu-btn { display: inline-flex !important; }
        }
      `}</style>
    </header>
  );
}
