const COLORS = ["var(--low)", "var(--medium)", "var(--high)"];

/** A risk rating or severity. Its color comes from its place on the project's own scale. */
export default function Rating({ value, scale = [] }) {
  const place = scale.indexOf(value);
  const color = COLORS[Math.min(2, Math.floor((place / (scale.length - 1)) * 3))];
  return (
    <span className="font-semibold" style={{ color: place < 0 ? undefined : color }}>
      {value}
    </span>
  );
}
