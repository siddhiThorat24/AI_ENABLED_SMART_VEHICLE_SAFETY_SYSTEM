import { useEffect, useMemo, useState } from "react";
import { Navigation } from "lucide-react";
import { useSocket } from "../context/WebSocketContext";
import { getPath } from "../lib/dataService";

const COLLEGE = { lat: 19.900303, lng: 74.48529 };
const COLLEGE_MAP =
  "https://www.google.com/maps/embed?pb=!1m18!1m12!1m3!1d7503.143227281571!2d74.4852899935791!3d19.90030300000001!2m3!1f0!2f0!3f0!3m2!1i1024!2i768!4f13.1!3m3!1m2!1s0x3bdc4474a245d261%3A0x806a6b9889186a80!2sSanjivani%20College%20of%20Engineering!5e0!3m2!1sen!2sin!4v1796198174120!5m2!1sen!2sin";

export default function LocationPage() {
  const { sensorData } = useSocket();
  const [path, setPath] = useState([]);

  useEffect(() => {
    (async () => {
      try {
        const p = await getPath(200);
        if (Array.isArray(p) && p.length) setPath(p);
      } catch (e) {
        console.warn("Failed to fetch path", e);
      }
    })();
  }, []);

  useEffect(() => {
    const loc = sensorData?.location;
    if (!loc || typeof loc.lat !== "number" || typeof loc.lng !== "number") return;
    setPath((prev) => {
      const last = prev[prev.length - 1];
      if (last && Math.abs(last.lat - loc.lat) < 1e-6 && Math.abs(last.lng - loc.lng) < 1e-6) return prev;
      const next = [...prev, loc];
      if (next.length > 300) next.shift();
      return next;
    });
  }, [sensorData]);

  const current = useMemo(() => sensorData?.location || path[path.length - 1] || COLLEGE, [sensorData, path]);

  return (
    <div className="page">
      <div>
        <div className="eyebrow">Telemetry</div>
        <h1 className="h1 mt-1.5">Vehicle location</h1>
        <p className="muted mt-1.5">Sanjivani College of Engineering, with the latest position reported by the vehicle.</p>
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-[1fr_300px]">
        <div className="overflow-hidden rounded-md border border-line" style={{ height: 520 }}>
          <iframe
            src={COLLEGE_MAP}
            title="Sanjivani College of Engineering"
            width="600"
            height="450"
            style={{ border: 0, width: "100%", height: "100%" }}
            allowFullScreen
            loading="lazy"
            referrerPolicy="strict-origin-when-cross-origin"
          />
        </div>

        <div className="space-y-4">
          <div className="card p-5">
            <div className="flex items-center justify-between">
              <span className="eyebrow">Current position</span>
              <Navigation size={13} className="text-accent-soft" />
            </div>
            <div className="mt-4 space-y-3">
              <div>
                <div className="text-[10px] uppercase tracking-[0.08em] text-ink-3">Latitude</div>
                <div className="mt-0.5 font-mono text-[14px] text-ink">
                  {typeof current?.lat === "number" ? current.lat.toFixed(6) : "—"}
                </div>
              </div>
              <div>
                <div className="text-[10px] uppercase tracking-[0.08em] text-ink-3">Longitude</div>
                <div className="mt-0.5 font-mono text-[14px] text-ink">
                  {typeof current?.lng === "number" ? current.lng.toFixed(6) : "—"}
                </div>
              </div>
              <div className="flex items-center justify-between border-t border-line pt-3">
                <span className="text-[12px] text-ink-3">Route points</span>
                <span className="font-mono text-[13px] text-ink-2">{path.length}</span>
              </div>
            </div>
          </div>

          <div className="card p-5">
            <div className="eyebrow">Session</div>
            <div className="mt-3 space-y-2.5">
              <div className="flex items-center justify-between text-[12px]">
                <span className="text-ink-3">Speed</span>
                <span className="tabular-nums text-ink-2">{sensorData?.speed ?? "—"} km/h</span>
              </div>
              <div className="flex items-center justify-between text-[12px]">
                <span className="text-ink-3">Status</span>
                <span className="text-ink-2">{sensorData?.status || "Normal"}</span>
              </div>
            </div>
            <p className="mt-4 border-t border-line pt-3 text-[11px] leading-relaxed text-ink-3">
              The route retains the most recent 300 positions reported by the vehicle.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}