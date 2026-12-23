import { Fragment } from 'react';
import { CopyButton } from './CopyButton';

type Lang = 'c' | 'llvm' | 'python' | 'bash';

interface CodeBlockProps {
  code: string;
  lang: Lang;
  title?: string;
  meta?: string;
  copyable?: boolean;
  maxHeight?: number;
}

const C_KEYWORDS = new Set([
  'int', 'void', 'if', 'else', 'return', 'for', 'while', 'const', 'char', 'double', 'float',
]);
const LLVM_OPCODES = new Set([
  'alloca', 'load', 'store', 'add', 'sub', 'mul', 'sdiv', 'udiv', 'srem', 'urem',
  'icmp', 'br', 'ret', 'call', 'tail', 'select', 'phi', 'switch', 'define', 'declare',
  'sgt', 'sge', 'slt', 'sle', 'eq', 'ne', 'nsw', 'nuw', 'noundef', 'dso_local', 'local_unnamed_addr',
]);
const LLVM_TYPES = new Set(['i1', 'i8', 'i32', 'i64', 'ptr', 'label', 'void', 'align']);
const PY_KEYWORDS = new Set([
  'def', 'return', 'if', 'elif', 'else', 'for', 'in', 'not', 'and', 'or', 'True', 'False', 'None',
  'raise', 'try', 'except', 'with', 'as', 'import', 'from', 'lambda', 'float', 'int', 'str',
]);

function highlightLine(line: string, lang: Lang) {
  if (lang === 'llvm') {
    const commentIdx = line.indexOf(';');
    const main = commentIdx >= 0 ? line.slice(0, commentIdx) : line;
    const comment = commentIdx >= 0 ? line.slice(commentIdx) : '';

    if (/^[A-Za-z_$.0-9-]+:\s*$/.test(main.trim())) {
      const m = main.match(/^(\s*[A-Za-z_$.0-9-]+:)(\s*)$/);
      return (
        <>
          <span className="tok-lbl">{m ? m[1] : main.trimEnd()}</span>
          {m && m[2]}
          {comment && <span className="tok-cmt">{comment}</span>}
        </>
      );
    }

    const parts = main.split(/(\s+|[,()=])/);
    return (
      <>
        {parts.map((tok, i) => {
          if (!tok) return null;
          if (/^@/.test(tok)) return <span key={i} className="tok-fn">{tok}</span>;
          if (/^%/.test(tok)) return <span key={i} className="tok-reg">{tok}</span>;
          if (/^#\d+$/.test(tok)) return <span key={i} className="tok-cmt">{tok}</span>;
          if (LLVM_OPCODES.has(tok)) return <span key={i} className="tok-op">{tok}</span>;
          if (LLVM_TYPES.has(tok)) return <span key={i} className="tok-type">{tok}</span>;
          if (/^-?\d+$/.test(tok)) return <span key={i} className="tok-num">{tok}</span>;
          return <Fragment key={i}>{tok}</Fragment>;
        })}
        {comment && <span className="tok-cmt">{comment}</span>}
      </>
    );
  }

  if (lang === 'c') {
    const trimmed = line.trim();
    if (trimmed.startsWith('//') || trimmed.startsWith('/*') || trimmed.startsWith('*') || trimmed.startsWith('*/')) {
      return <span className="tok-cmt">{line}</span>;
    }
    if (trimmed.startsWith('#include')) {
      return <span className="tok-type">{line}</span>;
    }
    const parts = line.split(/("[^"]*"|\s+|[(),;={}+*\->]+)/);
    return (
      <>
        {parts.map((tok, i) => {
          if (!tok) return null;
          if (tok.startsWith('"')) return <span key={i} className="tok-str">{tok}</span>;
          if (C_KEYWORDS.has(tok)) return <span key={i} className="tok-kw">{tok}</span>;
          if (/^-?\d+$/.test(tok)) return <span key={i} className="tok-num">{tok}</span>;
          if (/^(printf|add_numbers|multiply_values|compute_product|subtract_values|find_difference|find_maximum|get_larger|main)$/.test(tok)) {
            return <span key={i} className="tok-fn">{tok}</span>;
          }
          return <Fragment key={i}>{tok}</Fragment>;
        })}
      </>
    );
  }

  if (lang === 'python') {
    const commentIdx = line.indexOf('#');
    const main = commentIdx >= 0 ? line.slice(0, commentIdx) : line;
    const comment = commentIdx >= 0 ? line.slice(commentIdx) : '';
    const parts = main.split(/("[^"]*"|'[^']*'|\s+|[(),:={}\[\].]+)/);
    return (
      <>
        {parts.map((tok, i) => {
          if (!tok) return null;
          if (tok.startsWith('"') || tok.startsWith("'")) return <span key={i} className="tok-str">{tok}</span>;
          if (PY_KEYWORDS.has(tok)) return <span key={i} className="tok-kw">{tok}</span>;
          if (/^-?\d+(\.\d+)?$/.test(tok)) return <span key={i} className="tok-num">{tok}</span>;
          return <Fragment key={i}>{tok}</Fragment>;
        })}
        {comment && <span className="tok-cmt">{comment}</span>}
      </>
    );
  }

  // bash
  if (line.trim().startsWith('#')) {
    return <span className="tok-cmt">{line}</span>;
  }
  return <span className="tok-fn">{line}</span>;
}

export function CodeBlock({ code, lang, title, meta, copyable = false, maxHeight }: CodeBlockProps) {
  const lines = code.split('\n');
  return (
    <div className="code-frame">
      {(title || meta || copyable) && (
        <div className="code-frame__head">
          <span style={{ color: '#F1EFE9', fontWeight: 500 }}>{title ?? lang.toUpperCase()}</span>
          <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
            {meta && <span>{meta}</span>}
            {copyable && <CopyButton text={code} />}
          </div>
        </div>
      )}
      <pre
        className="code-frame__pre"
        style={maxHeight ? { maxHeight: `${maxHeight}px`, overflowY: 'auto' } : undefined}
      >
        <code>
          {lines.map((ln, idx) => (
            <div key={idx}>{highlightLine(ln, lang)}{ln === '' ? ' ' : ''}</div>
          ))}
        </code>
      </pre>
    </div>
  );
}
