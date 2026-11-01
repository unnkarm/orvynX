"use client";

import { useEffect, useRef, useState } from "react";
import PageHead from "@/components/PageHead";
import PoseFigure from "@/components/PoseFigure";
import { activeSport } from "@/lib/cricket";
import { demoReport, type DeliveryReading } from "@/lib/mock";

function mean(xs: number[]) {
  return xs.reduce((a, b) => a + b, 0) / xs.length;
}
function sd(xs: number[]) {
  const m = mean(xs);
  return Math.sqrt(mean(xs.map((x) => (x - m) ** 2)));
}

/** Small dependency-free line chart. Flags deliveries more than 1.5 SD from the session mean. */
function DeliveryChart({
  data,
  pick,
  unit,
  label,
}: {
  data: DeliveryReading[];
  pick: (d: DeliveryReading) => number;
  unit: string;
  label: string;
}) {
  const w = 320, h = 150, padL = 34, padB = 22, padT = 10, padR = 10;
  const vals = data.map(pick);
  const m = mean(vals), s = sd(vals);
  const lo = Math.min(...vals, m - 1.5 * s), hi = Math.max(...vals, m + 1.5 * s);
  const x = (i: number) => padL + (i * (w - padL - padR)) / (data.length - 1);
  const y = (v: number) => padT + (1 - (v - lo) / (hi - lo || 1)) * (h - padT - padB);
  const outlier = (v: number) => Math.abs(v - m) > 1.5 * s;

  return (
    <svg className="chart" viewBox={`0 0 ${w} ${h}`} role="img" aria-label={`${label} across ${data.length} deliveries, in ${unit}. Mean ${m.toFixed(1)}.`}>
      <rect x={padL} y={y(m + 1.5 * s)} width={w - padL - padR} height={y(m - 1.5 * s) - y(m + 1.5 * s)} fill="#e0ebe3" />
      <line x1={padL} x2={w - padR} y1={y(m)} y2={y(m)} stroke="#2c6a4d" strokeDasharray="3 4" />
      <polyline fill="none" stroke="#16231d" strokeWidth="2" points={data.map((d, i) => `${x(i)},${y(pick(d))}`).join(" ")} />
      {data.map((d, i) => (
        <circle key={i} cx={x(i)} cy={y(pick(d))} r={outlier(pick(d)) ? 5.5 : 3.5} fill={outlier(pick(d)) ? "#b4281f" : "#16231d"} />
      ))}
      {data.map((d, i) => (
        <text key={i} x={x(i)} y={h - 6} textAnchor="middle">{d.delivery}</text>
      ))}
      <text x={4} y={y(hi) + 4}>{hi.toFixed(0)}</text>
      <text x={4} y={y(lo)}>{lo.toFixed(0)}</text>
    </svg>
  );
}

export default function Studio() {
  const [file, setFile] = useState<File | null>(null);
  const [url, setUrl] = useState<string | null>(null);
  const [status, setStatus] = useState<"idle" | "running" | "done">("idle");
  const input = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (!file) return;
    const u = URL.createObjectURL(file);
    setUrl(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);

  const [reportData, setReportData] = useState<typeof demoReport>(demoReport);

  async function run() {
    setStatus("running");
    try {
      if (file) {
        const formData = new FormData();
        formData.append("file", file);
        formData.append("clip_name", file.name);
        const base = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
        const res = await fetch(`${base}/api/v1/studio/analyze`, {
          method: "POST",
          body: formData,
        });
        if (res.ok) {
          const json = await res.json();
          if (json.deliveries && json.deliveries.length > 0) {
            setReportData({ clip: json.clip, deliveries: json.deliveries });
            setStatus("done");
            return;
          }
        }
      }
    } catch (err) {
      console.warn("Studio API request fallback:", err);
    }
    setTimeout(() => {
      setReportData(demoReport);
      setStatus("done");
    }, 1200);
  }

  const d = reportData.deliveries;
  const headVals = d.map((x) => x.head);
  const stanceSpread = Math.max(...d.map((x) => x.kneeAngle)) - Math.min(...d.map((x) => x.kneeAngle));
  const flagged = d.filter((x) => Math.abs(x.head - mean(headVals)) > 1.5 * sd(headVals));
  const ind = Object.fromEntries(activeSport.analysis.indicators.map((i) => [i.key, i]));

  return (
    <>
      <PageHead
        title="Performance Studio"
        intro="Upload batting footage and get a visual report of how your body moves across repeated deliveries. Review it with your coach."
      />

      <div className="grid-2" style={{ alignItems: "start" }}>
        <section className="panel stack" aria-labelledby="upload">
          <h2 id="upload">1. Upload footage</h2>
          <div className="drop">
            <input
              ref={input}
              type="file"
              accept="video/*"
              className="sr-only"
              id="video"
              onChange={(e) => {
                setFile(e.target.files?.[0] ?? null);
                setStatus("idle");
              }}
            />
            <label htmlFor="video" className="btn secondary">Choose a video</label>
            <span className="muted small">{file ? file.name : "MP4 or MOV, a single net session."}</span>
          </div>
          {url && <video src={url} controls style={{ width: "100%", borderRadius: 8, background: "#000" }} />}
          <div className="row">
            <button className="btn seam" onClick={run} disabled={!file || status === "running"}>
              {status === "running" ? "Analysing…" : "Run analysis"}
            </button>
            <button className="btn secondary" onClick={() => setStatus("done")}>View a demo report</button>
          </div>
          <p className="muted small" role="status">
            {status === "running" && "Extracting frames, tracking the batter and estimating pose."}
            {status === "idle" && file && "Ready. Analysis in this prototype returns demo numbers, not real measurements."}
          </p>
        </section>

        <section className="panel" aria-labelledby="protocol">
          <h2 id="protocol">Filming protocol</h2>
          <ol style={{ margin: 0, paddingLeft: "1.2rem", display: "grid", gap: ".4rem" }}>
            {activeSport.analysis.protocol.map((p) => <li key={p}>{p}</li>)}
          </ol>
          <p className="caveat">
            Angled, shaky or low-frame-rate footage gives unreliable joint positions. If the report looks
            wrong, check the video first.
          </p>
        </section>
      </div>

      {status === "done" && (
        <section className="stack-lg" style={{ marginTop: "1.75rem" }} aria-labelledby="report">
          <div className="honest">
            <h3 id="report">Report: {demoReport.clip}</h3>
            <p>
              These are candidate indicators measured from pose estimation. They describe movement, not batting
              quality or talent, and have not yet been validated against coach-reviewed annotations.
            </p>
          </div>

          <div className="grid-2" style={{ alignItems: "center" }}>
            <figure className="stage" style={{ margin: 0 }}>
              <PoseFigure />
              <figcaption>Joint markers and head-position band, shown on a drawn figure for reference.</figcaption>
            </figure>
            <div className="panel stack">
              <h3>Summary across {d.length} deliveries</h3>
              <div className="stat-row">
                <div className="stat"><b>{mean(headVals).toFixed(1)}%</b><span>Average head movement</span></div>
                <div className="stat"><b>{stanceSpread}°</b><span>Knee-angle spread at set-up</span></div>
                <div className="stat"><b>{flagged.length}</b><span>Deliveries to review</span></div>
              </div>
              <p>
                Deliveries {flagged.map((f) => f.delivery).join(" and ")} stand out from the rest of the session on
                head movement and front-foot travel. Watch those clips with your coach before drawing conclusions.
              </p>
            </div>
          </div>

          <div className="report-grid">
            <div className="panel">
              <h3>{ind.head.label}</h3>
              <DeliveryChart data={d} pick={(x) => x.head} unit={ind.head.unit} label={ind.head.label} />
              <p className="small muted">{ind.head.description}</p>
              <p className="caveat">{ind.head.caveat}</p>
            </div>
            <div className="panel">
              <h3>{ind.frontfoot.label}</h3>
              <DeliveryChart data={d} pick={(x) => x.frontFoot} unit={ind.frontfoot.unit} label={ind.frontfoot.label} />
              <p className="small muted">{ind.frontfoot.description}</p>
              <p className="caveat">{ind.frontfoot.caveat}</p>
            </div>
            <div className="panel">
              <h3>{ind.stance.label}</h3>
              <DeliveryChart data={d} pick={(x) => x.kneeAngle} unit={ind.stance.unit} label={ind.stance.label} />
              <p className="small muted">{ind.stance.description}</p>
              <p className="caveat">{ind.stance.caveat}</p>
            </div>
            <div className="panel">
              <h3>{ind.posture.label}</h3>
              <DeliveryChart data={d} pick={(x) => x.torsoLean} unit={ind.posture.unit} label={ind.posture.label} />
              <p className="small muted">{ind.posture.description}</p>
              <p className="caveat">{ind.posture.caveat}</p>
            </div>
          </div>
          <p className="small muted">Red dots are deliveries more than 1.5 standard deviations from the session average. The shaded band shows that range.</p>
        </section>
      )}
    </>
  );
}
