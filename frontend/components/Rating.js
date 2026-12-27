const LEVELS = ["low", "medium", "high"];

/** "low", "medium" or "high", from the place of the value on the project's own scale. */
export function levelOf(value, scale) {
  const place = scale.indexOf(value);
  return LEVELS[Math.min(2, Math.floor((place / (scale.length - 1)) * 3))];
}

/** A risk rating or severity, in the color of its level. */
export default function Rating({ value, scale = [] }) {
  const level = levelOf(value, scale);
  return (
    <span className="font-semibold" style={{ color: level && `var(--${level})` }}>
      {value}
    </span>
  );
}
