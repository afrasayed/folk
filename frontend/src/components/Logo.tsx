/**
 * FolkSense mark — the "leaf-eye": a leaf (the field) whose centre is an eye
 * (observation). The midrib breaks around the terracotta pupil/seed.
 *
 * tone="solid"  forest tile, for light backgrounds
 * tone="glass"  frosted tile, for the dark sidebar / hero
 */
export function LogoMark({
  size = 40,
  tone = "solid",
}: {
  size?: number;
  tone?: "solid" | "glass";
}) {
  const glass = tone === "glass";
  return (
    <span className={`brand-mark ${glass ? "brand-mark-glass" : ""}`} style={{ width: size, height: size }}>
      <svg viewBox="0 0 64 64" width="100%" height="100%" aria-hidden="true">
        {!glass && <rect width="64" height="64" rx="16" fill="#244B3B" />}
        <path d="M15 49C15 29.5 29.5 15 49 15C49 34.5 34.5 49 15 49Z" fill="#E3E9DD" />
        <path
          d="M15 49L26.4 37.6M37.6 26.4L44 20"
          stroke="#244B3B"
          strokeWidth="2.4"
          strokeLinecap="round"
        />
        <circle cx="32" cy="32" r="6" fill="#B87555" />
      </svg>
    </span>
  );
}

/** "Folk" set light, "Sense" set bold — knowledge held lightly, checked firmly. */
export function Wordmark({ suffix }: { suffix?: string }) {
  return (
    <span className="brand-name">
      <span className="brand-folk">Folk</span>Sense
      {suffix && <span className="brand-suffix">{suffix}</span>}
    </span>
  );
}
