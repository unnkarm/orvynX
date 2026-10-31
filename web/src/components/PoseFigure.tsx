/**
 * Illustrative side-on batting stance with body-joint markers.
 * Hand-placed coordinates, not output from a model.
 */
const J = {
  head: [190, 70],
  neck: [192, 104],
  shoulder: [194, 116],
  elbow: [224, 152],
  hands: [238, 192],
  hip: [184, 196],
  frontKnee: [224, 258],
  frontAnkle: [240, 318],
  backKnee: [168, 260],
  backAnkle: [148, 318],
  batTip: [270, 308],
} as const;

type P = readonly [number, number];

export default function PoseFigure({ showHeadBand = true }: { showHeadBand?: boolean }) {
  const bones: [P, P][] = [
    [J.neck, J.shoulder],
    [J.shoulder, J.hip],
    [J.shoulder, J.elbow],
    [J.elbow, J.hands],
    [J.hip, J.frontKnee],
    [J.frontKnee, J.frontAnkle],
    [J.hip, J.backKnee],
    [J.backKnee, J.backAnkle],
  ];
  const joints: P[] = [J.neck, J.shoulder, J.elbow, J.hands, J.hip, J.frontKnee, J.frontAnkle, J.backKnee, J.backAnkle];

  return (
    <svg viewBox="0 0 400 360" role="img" aria-label="Illustration of a side-on batting stance with joint markers and a head-position band">
      {/* ground and crease */}
      <line x1="20" y1="322" x2="380" y2="322" stroke="#8fb39f" strokeWidth="2" />
      <line x1="300" y1="322" x2="300" y2="306" stroke="#8fb39f" strokeWidth="2" />
      <rect x="348" y="226" width="6" height="96" fill="#e8f0ea" opacity=".85" />
      <text x="296" y="342" fontSize="11" fill="#b9d0c2" textAnchor="middle">crease</text>

      {/* head stability band */}
      {showHeadBand && (
        <g>
          <rect x="176" y="40" width="28" height="270" fill="#ffffff" opacity=".07" />
          <line x1="190" y1="40" x2="190" y2="310" stroke="#e5a49e" strokeDasharray="4 5" strokeWidth="1.5" />
        </g>
      )}

      {/* bat */}
      <line x1={J.hands[0]} y1={J.hands[1]} x2={J.batTip[0]} y2={J.batTip[1]} stroke="#b58a3d" strokeWidth="9" strokeLinecap="round" />

      {/* skeleton, drawn in on load */}
      <g stroke="#f1f4ef" strokeWidth="4" strokeLinecap="round" fill="none">
        {bones.map(([a, b], i) => (
          <line key={i} x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} className="drawn" />
        ))}
      </g>

      {/* joints */}
      {joints.map((p, i) => (
        <circle key={i} cx={p[0]} cy={p[1]} r="5.5" fill="#1d4a35" stroke="#f1f4ef" strokeWidth="2.5" />
      ))}
      <circle cx={J.head[0]} cy={J.head[1]} r="24" fill="none" stroke="#f1f4ef" strokeWidth="4" />
      <circle cx={J.head[0]} cy={J.head[1]} r="6" fill="#b4281f" stroke="#f1f4ef" strokeWidth="2.5" />

      {showHeadBand && (
        <text x="212" y="50" fontSize="12" fill="#f3c7c2">head position tracked</text>
      )}
    </svg>
  );
}
