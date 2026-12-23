interface SectionHeaderProps {
  index: string;
  label: string;
  title: React.ReactNode;
  lead?: string;
}

export function SectionHeader({ index, label, title, lead }: SectionHeaderProps) {
  return (
    <header style={{ marginBottom: 'clamp(2rem, 4vw, 3.25rem)' }}>
      <div className="section-index">
        <strong>{index}</strong>
        <span className="rule" aria-hidden="true" />
        <span>{label}</span>
      </div>
      <h2 className="section-title">{title}</h2>
      {lead && <p className="section-lead">{lead}</p>}
    </header>
  );
}
