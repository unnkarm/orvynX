"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import PageHead from "@/components/PageHead";
import { activeSport } from "@/lib/cricket";
import { api, apiBase } from "@/lib/api";
import { useSession } from "@/lib/session";

type VideoRecord = {
  id: string;
  original_filename: string;
  camera_angle: "side_on" | "front_on" | "other";
  upload_status: string;
  file_size: number;
  duration: number;
  frame_rate: number;
  width: number;
  height: number;
  created_at: string;
  latest_analysis_id?: string | null;
  latest_analysis_status?: string | null;
};

type Frame = {
  id: string;
  timestamp: number;
  frame_number: number;
  detection_quality: number;
  has_pose: boolean;
  has_visualization: boolean;
};

type Metric = {
  metric_name: string;
  metric_value: number | null;
  unit: string;
  timestamp: number;
  frame_number?: number;
  confidence: number;
  availability_status: string;
  details: { reason?: string; input_landmarks?: string[] };
};

type Analysis = {
  id: string;
  video_id: string;
  processing_status: "queued" | "processing" | "completed" | "failed";
  model_version: string;
  result: {
    video?: { duration: number; frame_rate: number; width: number; height: number };
    pose_detection?: { sampled_frame_count: number; frames_with_pose: number; mean_detection_quality: number };
    limitations?: string[];
    empty_reason?: string | null;
  };
  error_message?: string | null;
  created_at: string;
  frames: Frame[];
  metrics: Metric[];
};

type AnalysisComparison = {
  left: { video: VideoRecord; analysis: Analysis };
  right: { video: VideoRecord; analysis: Analysis };
};

const MAX_VIDEO_BYTES = 100 * 1024 * 1024;
const FILE_TYPES = new Set(["video/mp4", "video/quicktime", "video/x-m4v", "video/avi", "video/x-msvideo"]);
const METRIC_LABELS: Record<string, string> = {
  knee_flexion_left: "Left knee flexion",
  knee_flexion_right: "Right knee flexion",
  trunk_lean: "Trunk lean",
  head_displacement: "Head displacement",
  hip_displacement: "Hip-centre displacement",
  shoulder_alignment: "Shoulder alignment",
  left_ankle_displacement: "Left ankle movement",
  right_ankle_displacement: "Right ankle movement",
};

async function request<T>(path: string, token: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      ...(init?.headers || {}),
    },
  });
  if (!response.ok) {
    const data = await response.json().catch(() => null);
    throw new Error(data?.detail || `Request failed (${response.status}).`);
  }
  return response.json() as Promise<T>;
}

function uploadWithProgress(
  token: string,
  file: File,
  cameraAngle: VideoRecord["camera_angle"],
  onProgress: (progress: number) => void,
): Promise<VideoRecord> {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    xhr.open("POST", `${apiBase}/api/v1/studio/videos`);
    xhr.setRequestHeader("Authorization", `Bearer ${token}`);
    xhr.upload.onprogress = (event) => {
      if (event.lengthComputable) onProgress(Math.round((event.loaded / event.total) * 100));
    };
    xhr.onerror = () => reject(new Error("Video upload failed. Check your connection and try again."));
    xhr.onload = () => {
      const payload = JSON.parse(xhr.responseText || "{}");
      if (xhr.status < 200 || xhr.status >= 300) {
        reject(new Error(payload.detail || `Video upload failed (${xhr.status}).`));
        return;
      }
      resolve(payload as VideoRecord);
    };
    const form = new FormData();
    form.append("file", file);
    form.append("camera_angle", cameraAngle);
    xhr.send(form);
  });
}

function MetricChart({ name, metrics }: { name: string; metrics: Metric[] }) {
  const points = metrics.filter((metric) => metric.metric_value !== null && metric.availability_status === "available");
  if (!points.length) return <p className="muted small">Unavailable: {metrics[0]?.details.reason || "required landmarks were not visible."}</p>;
  const values = points.map((point) => point.metric_value as number);
  const min = Math.min(...values), max = Math.max(...values);
  const width = 360, height = 120, pad = 18;
  const coords = points.map((point, index) => {
    const x = pad + (index * (width - pad * 2)) / Math.max(points.length - 1, 1);
    const y = height - pad - ((point.metric_value! - min) / (max - min || 1)) * (height - pad * 2);
    return { point, x, y };
  });
  return (
    <>
      {points.length > 1 ? (
        <svg className="chart" viewBox={`0 0 ${width} ${height}`} role="img" aria-label={`${METRIC_LABELS[name] || name} over time`}>
          <polyline fill="none" stroke="#2c6a4d" strokeWidth="2" points={coords.map(({ x, y }) => `${x},${y}`).join(" ")} />
          {coords.map(({ point, x, y }) => <circle key={`${point.frame_number}-${point.timestamp}`} cx={x} cy={y} r="3.5" fill="#16231d"><title>{point.timestamp.toFixed(2)}s: {point.metric_value?.toFixed(2)} {point.unit}</title></circle>)}
        </svg>
      ) : (
        <p><b>{values[0].toFixed(2)} {points[0].unit}</b> at {points[0].timestamp.toFixed(2)}s</p>
      )}
      <p className="muted small">{points.length} measurable sample{points.length === 1 ? "" : "s"} · values are image-plane estimates.</p>
    </>
  );
}

export default function Studio() {
  const { session, ready } = useSession();
  const [file, setFile] = useState<File | null>(null);
  const [localPreview, setLocalPreview] = useState<string | null>(null);
  const [storedPreview, setStoredPreview] = useState<string | null>(null);
  const [cameraAngle, setCameraAngle] = useState<VideoRecord["camera_angle"]>("side_on");
  const [history, setHistory] = useState<VideoRecord[]>([]);
  const [selectedVideo, setSelectedVideo] = useState<VideoRecord | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [comparison, setComparison] = useState<AnalysisComparison | null>(null);
  const [compareLeftId, setCompareLeftId] = useState("");
  const [compareRightId, setCompareRightId] = useState("");
  const [compareFrameIndex, setCompareFrameIndex] = useState<[number, number]>([0, 0]);
  const [compareFrameUrls, setCompareFrameUrls] = useState<Record<string, string>>({});
  const [compareBusy, setCompareBusy] = useState(false);
  const [frameUrls, setFrameUrls] = useState<Record<string, string>>({});
  const [progress, setProgress] = useState(0);
  const [busy, setBusy] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);
  const [error, setError] = useState("");
  const inputRef = useRef<HTMLInputElement>(null);

  const loadHistory = useCallback(async () => {
    if (!session?.token || session.role !== "athlete") return;
    setLoadingHistory(true);
    try {
      setHistory(await request<VideoRecord[]>("/api/v1/studio/videos", session.token));
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load analysis history.");
    } finally {
      setLoadingHistory(false);
    }
  }, [session?.token, session?.role]);

  useEffect(() => { void loadHistory(); }, [loadHistory]);

  useEffect(() => {
    if (!file) {
      setLocalPreview(null);
      return;
    }
    const objectUrl = URL.createObjectURL(file);
    setLocalPreview(objectUrl);
    return () => URL.revokeObjectURL(objectUrl);
  }, [file]);

  useEffect(() => {
    if (!selectedVideo || !session?.token) {
      setStoredPreview(null);
      return;
    }
    let active = true;
    let objectUrl: string | null = null;
    fetch(`${apiBase}/api/v1/studio/videos/${selectedVideo.id}/file`, {
      headers: { Authorization: `Bearer ${session.token}` },
    })
      .then(async (response) => {
        if (!response.ok) throw new Error("Could not load the private video preview.");
        objectUrl = URL.createObjectURL(await response.blob());
        if (active) setStoredPreview(objectUrl);
      })
      .catch((err: Error) => { if (active) setError(err.message); });
    return () => {
      active = false;
      if (objectUrl) URL.revokeObjectURL(objectUrl);
    };
  }, [selectedVideo?.id, session?.token]);

  useEffect(() => {
    if (!analysis || !session?.token) {
      setFrameUrls({});
      return;
    }
    let active = true;
    const objectUrls: string[] = [];
    Promise.all(analysis.frames.filter((frame) => frame.has_visualization).map(async (frame) => {
      const response = await fetch(`${apiBase}/api/v1/studio/video-analyses/${analysis.id}/frames/${frame.id}`, {
        headers: { Authorization: `Bearer ${session.token}` },
      });
      if (!response.ok) throw new Error("Could not load an annotated frame.");
      const url = URL.createObjectURL(await response.blob());
      objectUrls.push(url);
      return [frame.id, url] as const;
    }))
      .then((entries) => {
        if (active) setFrameUrls(Object.fromEntries(entries.filter((entry): entry is readonly [string, string] => entry !== null)));
      })
      .catch((err: Error) => { if (active) setError(err.message); });
    return () => {
      active = false;
      objectUrls.forEach((url) => URL.revokeObjectURL(url));
    };
  }, [analysis, session?.token]);

  useEffect(() => {
    if (!comparison || !session?.token) {
      setCompareFrameUrls({});
      return;
    }
    let active = true;
    const objectUrls: string[] = [];
    const reports = [comparison.left.analysis, comparison.right.analysis];
    Promise.all(reports.flatMap((report) => report.frames.filter((frame) => frame.has_visualization).map(async (frame) => {
      const response = await fetch(`${apiBase}/api/v1/studio/video-analyses/${report.id}/frames/${frame.id}`, {
        headers: { Authorization: `Bearer ${session.token}` },
      });
      if (!response.ok) throw new Error("Could not load a comparison frame.");
      const url = URL.createObjectURL(await response.blob());
      objectUrls.push(url);
      return [frame.id, url] as const;
    })))
      .then((entries) => { if (active) setCompareFrameUrls(Object.fromEntries(entries)); })
      .catch((err: Error) => { if (active) setError(err.message); });
    return () => {
      active = false;
      objectUrls.forEach((url) => URL.revokeObjectURL(url));
    };
  }, [comparison, session?.token]);

  function chooseFile(candidate?: File) {
    setError("");
    setAnalysis(null);
    setSelectedVideo(null);
    if (!candidate) {
      setFile(null);
      return;
    }
    if (!FILE_TYPES.has(candidate.type)) {
      setError("Choose a supported MP4, MOV, M4V, or AVI video.");
      return;
    }
    if (candidate.size > MAX_VIDEO_BYTES) {
      setError("The maximum video upload size is 100 MB.");
      return;
    }
    setFile(candidate);
  }

  async function runAnalysis() {
    if (!file || !session?.token || session.role !== "athlete") {
      setError("Sign in with an athlete account and choose a video to begin.");
      return;
    }
    setBusy(true);
    setProgress(0);
    setError("");
    setAnalysis(null);
    try {
      const video = await uploadWithProgress(session.token, file, cameraAngle, setProgress);
      setSelectedVideo(video);
      await loadHistory();
      const queued = await request<Analysis>(
        `/api/v1/studio/videos/${video.id}/analyze`,
        session.token,
        { method: "POST" },
      );
      setAnalysis(queued);
      let latest = queued;
      const deadline = Date.now() + 180_000;
      while (["queued", "processing"].includes(latest.processing_status) && Date.now() < deadline) {
        await new Promise((resolve) => setTimeout(resolve, 1200));
        latest = await request<Analysis>(`/api/v1/studio/video-analyses/${queued.id}`, session.token);
        setAnalysis(latest);
        if (latest.processing_status === "completed" || latest.processing_status === "failed") break;
      }
      await loadHistory();
      if (latest.processing_status === "queued" || latest.processing_status === "processing") {
        setError("Analysis is still running. You can reopen it from history.");
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : "Video analysis failed.");
    } finally {
      setBusy(false);
    }
  }

  async function openHistory(video: VideoRecord) {
    setSelectedVideo(video);
    setFile(null);
    setError("");
    setAnalysis(null);
    if (!session?.token || !video.latest_analysis_id) return;
    try {
      setAnalysis(await request<Analysis>(`/api/v1/studio/video-analyses/${video.latest_analysis_id}`, session.token));
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not load this report.");
    }
  }

  async function compareReports() {
    const leftVideo = history.find((video) => video.id === compareLeftId);
    const rightVideo = history.find((video) => video.id === compareRightId);
    if (!session?.token || !leftVideo?.latest_analysis_id || !rightVideo?.latest_analysis_id) {
      setError("Choose two completed reports to compare.");
      return;
    }
    if (leftVideo.id === rightVideo.id || leftVideo.camera_angle !== rightVideo.camera_angle) {
      setError("Choose two different reports recorded from the same camera angle.");
      return;
    }
    setCompareBusy(true);
    setError("");
    try {
      const [leftAnalysis, rightAnalysis] = await Promise.all([
        request<Analysis>(`/api/v1/studio/video-analyses/${leftVideo.latest_analysis_id}`, session.token),
        request<Analysis>(`/api/v1/studio/video-analyses/${rightVideo.latest_analysis_id}`, session.token),
      ]);
      if (leftAnalysis.processing_status !== "completed" || rightAnalysis.processing_status !== "completed") {
        throw new Error("Both reports must be completed before comparison.");
      }
      setComparison({ left: { video: leftVideo, analysis: leftAnalysis }, right: { video: rightVideo, analysis: rightAnalysis } });
      setCompareFrameIndex([0, 0]);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not compare these reports.");
    } finally {
      setCompareBusy(false);
    }
  }

  async function deleteVideo(video: VideoRecord) {
    if (!session?.token || !confirm(`Delete ${video.original_filename} and its analysis? This cannot be undone.`)) return;
    try {
      await request(`/api/v1/studio/videos/${video.id}`, session.token, { method: "DELETE" });
      setHistory((previous) => previous.filter((item) => item.id !== video.id));
      if (selectedVideo?.id === video.id) {
        setSelectedVideo(null);
        setAnalysis(null);
      }
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not delete the video.");
    }
  }

  function downloadReport() {
    if (!analysis || !selectedVideo) return;
    const blob = new Blob([JSON.stringify({ video: selectedVideo, analysis }, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = `orvyn-analysis-${analysis.id}.json`;
    link.click();
    URL.revokeObjectURL(url);
  }

  const previewUrl = localPreview || storedPreview;
  const metricGroups = Object.groupBy(analysis?.metrics || [], (metric) => metric.metric_name);
  const poseQuality = analysis?.result.pose_detection;
  const canUpload = ready && session?.role === "athlete" && Boolean(session.token);
  const completedVideos = history.filter((video) => video.latest_analysis_status === "completed");
  const comparisonRows = useMemo(() => {
    if (!comparison) return [];
    const aggregate = (report: Analysis) => {
      const grouped = new Map<string, Metric[]>();
      for (const metric of report.metrics) {
        if (metric.availability_status !== "available" || metric.metric_value === null) continue;
        grouped.set(metric.metric_name, [...(grouped.get(metric.metric_name) || []), metric]);
      }
      return grouped;
    };
    const left = aggregate(comparison.left.analysis);
    const right = aggregate(comparison.right.analysis);
    return [...left.keys()].flatMap((name) => {
      const before = left.get(name) || [];
      const after = right.get(name) || [];
      if (!after.length || before[0].unit !== after[0].unit) return [];
      const leftMean = before.reduce((total, point) => total + (point.metric_value || 0), 0) / before.length;
      const rightMean = after.reduce((total, point) => total + (point.metric_value || 0), 0) / after.length;
      return [{ name, leftMean, rightMean, change: rightMean - leftMean, unit: before[0].unit, leftCount: before.length, rightCount: after.length }];
    });
  }, [comparison]);

  return (
    <>
      <PageHead title="Performance Studio" intro="Review measurable movement indicators from your batting footage. Analysis is based on 2D pose landmarks and is not a score of batting ability." />
      <div className="grid-2" style={{ alignItems: "start" }}>
        <section className="panel stack" aria-labelledby="upload">
          <h2 id="upload">Upload batting footage</h2>
          <p className="muted small">MP4, MOV, M4V or AVI · up to 100 MB and 180 seconds.</p>
          <label className="field">
            <span>Camera angle</span>
            <select value={cameraAngle} onChange={(event) => setCameraAngle(event.target.value as VideoRecord["camera_angle"])} disabled={busy}>
              <option value="side_on">Side-on</option>
              <option value="front_on">Front-on</option>
              <option value="other">Other</option>
            </select>
          </label>
          <div className="drop">
            <input ref={inputRef} type="file" accept="video/mp4,video/quicktime,video/x-m4v,video/x-msvideo" className="sr-only" id="video" onChange={(event) => chooseFile(event.target.files?.[0])} />
            <label htmlFor="video" className="btn secondary">Choose a video</label>
            <span className="muted small">{file?.name || "Select a cricket batting recording."}</span>
          </div>
          {previewUrl && <video src={previewUrl} controls preload="metadata" style={{ width: "100%", borderRadius: 8, background: "#000" }} />}
          {busy && (
            <div className="stack">
              <progress max={100} value={progress} aria-label="Video upload progress" />
              <p className="muted small" role="status">{progress < 100 ? `Uploading ${progress}%` : `Processing with MediaPipe…`}</p>
            </div>
          )}
          <button className="btn seam" onClick={() => void runAnalysis()} disabled={!file || !canUpload || busy}>
            {busy ? "Analysing…" : "Upload and analyse"}
          </button>
          {!canUpload && ready && <p className="muted small">Sign in as an athlete to upload private footage.</p>}
          {error && <p className="caveat" role="alert">{error}</p>}
        </section>

        <section className="panel" aria-labelledby="protocol">
          <h2 id="protocol">Filming protocol</h2>
          <ol style={{ margin: 0, paddingLeft: "1.2rem", display: "grid", gap: ".4rem" }}>
            {activeSport.analysis.protocol.map((protocol) => <li key={protocol}>{protocol}</li>)}
          </ol>
          <p className="caveat">Use a steady, well-lit view with one athlete fully visible. A single 2D camera cannot recover true 3D joint positions; camera perspective and occlusion affect measurements.</p>
        </section>
      </div>

      <section className="stack" style={{ marginTop: "1.75rem" }} aria-labelledby="history">
        <h2 id="history">Analysis history</h2>
        <section className="panel stack" aria-labelledby="compare-reports">
          <div>
            <h3 id="compare-reports">Compare two sessions</h3>
            <p className="muted small">Only completed reports from the same camera angle can be compared. Values are differences in available 2D measurements, not technique scores.</p>
          </div>
          <div className="grid-2">
            {[{ label: "Session A", value: compareLeftId, update: setCompareLeftId }, { label: "Session B", value: compareRightId, update: setCompareRightId }].map((choice) => (
              <label className="field" key={choice.label}><span>{choice.label}</span>
                <select value={choice.value} onChange={(event) => choice.update(event.target.value)}>
                  <option value="">Select a completed session</option>
                  {completedVideos.filter((video) => !compareLeftId || video.camera_angle === history.find((item) => item.id === compareLeftId)?.camera_angle).map((video) => (
                    <option key={video.id} value={video.id}>{video.original_filename} · {video.camera_angle.replace("_", "-")} · {video.created_at.slice(0, 10)}</option>
                  ))}
                </select>
              </label>
            ))}
          </div>
          <button type="button" className="btn seam" onClick={() => void compareReports()} disabled={compareBusy || !compareLeftId || !compareRightId}>
            {compareBusy ? "Loading reports…" : "Compare sessions"}
          </button>
          {comparison && (
            <div className="stack">
              <div className="grid-2">
                {([comparison.left, comparison.right] as const).map(({ video, analysis: report }, side) => {
                  const frames = report.frames.filter((frame) => frame.has_visualization);
                  const index = Math.min(compareFrameIndex[side], Math.max(0, frames.length - 1));
                  const frame = frames[index];
                  return (
                    <figure className="panel" key={video.id}>
                      <figcaption><strong>{side === 0 ? "Session A" : "Session B"} · {video.original_filename}</strong><p className="muted small">{video.camera_angle.replace("_", "-")} · {video.created_at.slice(0, 10)}</p></figcaption>
                      {frame && compareFrameUrls[frame.id] ? <img src={compareFrameUrls[frame.id]} alt={`Pose overlay at ${frame.timestamp.toFixed(2)} seconds`} style={{ width: "100%", marginTop: ".5rem", borderRadius: 6 }} /> : <p className="muted small" style={{ marginTop: ".5rem" }}>No annotated frames are available in this report.</p>}
                      {frames.length > 0 && <label className="field" style={{ marginTop: ".5rem" }}><span>Sampled frame {index + 1} of {frames.length} · {frame?.timestamp.toFixed(2)}s</span><input type="range" min={0} max={frames.length - 1} value={index} onChange={(event) => setCompareFrameIndex((previous) => side === 0 ? [Number(event.target.value), previous[1]] : [previous[0], Number(event.target.value)])} /></label>}
                    </figure>
                  );
                })}
              </div>
              {comparisonRows.length ? (
                <div className="panel">
                  <h3>Available measured samples</h3>
                  <div className="stack" style={{ marginTop: ".5rem" }}>
                    {comparisonRows.map((row) => (
                      <div className="row between" key={row.name} style={{ borderBottom: "1px solid var(--line)", padding: ".4rem 0" }}>
                        <span>{METRIC_LABELS[row.name] || row.name}</span>
                        <span className="small">{row.leftMean.toFixed(2)} → {row.rightMean.toFixed(2)} {row.unit} <span className="muted">({row.change > 0 ? "+" : ""}{row.change.toFixed(2)} · {row.leftCount}/{row.rightCount} samples)</span></span>
                      </div>
                    ))}
                  </div>
                  <p className="muted small" style={{ marginTop: ".5rem" }}>Means include only available samples with matching metric names and units. Frame sampling, occlusion and camera setup can affect the measurements.</p>
                </div>
              ) : <p className="muted small">No comparable metrics are available in both reports.</p>}
            </div>
          )}
        </section>
        {loadingHistory && <p className="muted" role="status">Loading your videos…</p>}
        {!loadingHistory && !history.length && <div className="panel"><p className="muted">No uploaded videos yet. Your saved reports will appear here.</p></div>}
        {history.map((video) => (
          <div className="panel row between" key={video.id} style={{ alignItems: "center" }}>
            <button type="button" className="link-button" onClick={() => void openHistory(video)}>
              <strong style={{ fontSize: "1rem", color: "var(--ink)" }}>{video.original_filename}</strong>
              <span className="muted small" style={{ display: "flex", alignItems: "center", gap: "0.5rem", flexWrap: "wrap", marginTop: "2px" }}>
                <span>{video.camera_angle.replace("_", "-")}</span>
                <span>·</span>
                <span>{video.duration.toFixed(1)}s</span>
                <span>·</span>
                <span className={
                  video.latest_analysis_status === "completed"
                    ? "tag"
                    : video.latest_analysis_status === "failed"
                    ? "tag seam"
                    : video.latest_analysis_status === "processing" || video.latest_analysis_status === "queued"
                    ? "tag stump"
                    : "tag plain"
                }>
                  {video.latest_analysis_status || "not analysed"}
                </span>
              </span>
            </button>
            <button type="button" className="btn small secondary" onClick={() => void deleteVideo(video)}>Delete</button>
          </div>
        ))}
      </section>

      {analysis && selectedVideo && (
        <section className="stack-lg" style={{ marginTop: "1.75rem" }} aria-labelledby="report">
          <div className="honest">
            <div className="row between">
              <h2 id="report">Movement report: {selectedVideo.original_filename}</h2>
              {analysis.processing_status === "completed" && <button className="btn small secondary" onClick={downloadReport}>Download report</button>}
            </div>
            <p>Status: <strong>{analysis.processing_status}</strong> · {selectedVideo.camera_angle.replace("_", "-")} · Model {analysis.model_version}</p>
            {analysis.error_message && <p className="caveat">{analysis.error_message}</p>}
            {analysis.result.empty_reason && <p className="muted">{analysis.result.empty_reason}</p>}
          </div>
          {poseQuality && (
            <div className="panel">
              <h3>Pose detection</h3>
              <p>{poseQuality.frames_with_pose} of {poseQuality.sampled_frame_count} sampled frames had a pose. Mean visibility: {(poseQuality.mean_detection_quality * 100).toFixed(0)}%.</p>
              <p className="muted small">{selectedVideo.width}×{selectedVideo.height} · {selectedVideo.frame_rate.toFixed(1)} fps · {selectedVideo.duration.toFixed(1)} seconds</p>
            </div>
          )}
          {!!analysis.frames.filter((frame) => frame.has_visualization).length && (
            <div className="report-grid">
              {analysis.frames.filter((frame) => frame.has_visualization).map((frame) => (
                <figure className="panel" key={frame.id}>
                  {frameUrls[frame.id] ? <img src={frameUrls[frame.id]} alt={`Pose overlay at ${frame.timestamp.toFixed(2)} seconds`} style={{ width: "100%", borderRadius: 8 }} /> : <p className="muted">Loading annotated frame…</p>}
                  <figcaption className="muted small">{frame.timestamp.toFixed(2)}s · visibility {(frame.detection_quality * 100).toFixed(0)}%</figcaption>
                </figure>
              ))}
            </div>
          )}
          {analysis.processing_status === "completed" && (
            <div className="report-grid">
              {Object.entries(metricGroups).map(([name, values]) => (
                <article className="panel" key={name}>
                  <h3>{METRIC_LABELS[name] || name}</h3>
                  <MetricChart name={name} metrics={values || []} />
                  <p className="muted small">Inputs: {(values?.[0]?.details.input_landmarks || []).join(", ")} · confidence from MediaPipe visibility.</p>
                </article>
              ))}
            </div>
          )}
          {analysis.result.limitations?.map((limitation) => <p className="caveat" key={limitation}>{limitation}</p>)}
        </section>
      )}
    </>
  );
}
