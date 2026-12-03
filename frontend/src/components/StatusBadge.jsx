import { label } from '../utils/format.js';

export default function StatusBadge({ value }) {
  if (!value) return null;
  return <span className={`badge badge-${value.toLowerCase()}`}>{label(value)}</span>;
}
