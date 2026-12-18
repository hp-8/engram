import { salience, SURFACE, type Kind } from "./memory";

const W = 560;
const H = 140;
const DAYS = 540;
const x = (d: number) => (d / DAYS) * W;
const y = (s: number) => H - (s / 1.2) * H;

function path(kind: Kind, until = DAYS) {
  const pts: string[] = [];
  for (let d = 0; d <= until; d += 6) pts.push(`${x(d).toFixed(1)},${y(salience(kind, d, 0)).toFixed(1)}`);
  return `M${pts.join(" L")}`;
}

export function Curve({ kind, supersededAt }: { kind: Kind; supersededAt?: number }) {
  const label = `${kind} salience over ${DAYS} days without recall`;
  return (
    <svg className="curve" viewBox={`-8 -8 ${W + 16} ${H + 30}`} role="img" aria-label={label}>
      <line className="curve__surface" x1={0} x2={W} y1={y(SURFACE)} y2={y(SURFACE)} />
      <text className="curve__note" x={W} y={y(SURFACE) - 6} textAnchor="end">
        surface line 0.25
      </text>
      {supersededAt ? (
        <>
          <path className="curve__line" d={path(kind, supersededAt)} />
          <line className="curve__drop" x1={x(supersededAt)} x2={x(supersededAt)} y1={y(1)} y2={y(0)} />
          <text className="curve__note curve__note--red" x={x(supersededAt) + 8} y={y(0.5)}>
            replaced
          </text>
        </>
      ) : (
        <path className="curve__line" d={path(kind)} />
      )}
      <line className="curve__axis" x1={0} x2={W} y1={H} y2={H} />
      {[0, 90, 180, 365, 540].map((d) => (
        <text key={d} className="curve__tick" x={x(d)} y={H + 20} textAnchor={d === 0 ? "start" : d === DAYS ? "end" : "middle"}>
          {d === 0 ? "day 0" : d}
        </text>
      ))}
    </svg>
  );
}
