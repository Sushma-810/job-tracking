export default function Spinner({ label = 'Loading…' }) {
  return (
    <div className="center-box" role="status" aria-live="polite">
      <span className="spinner" aria-hidden="true" />
      <span className="muted">{label}</span>
    </div>
  );
}
