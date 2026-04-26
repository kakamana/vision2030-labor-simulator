"use client";

import { useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type SectorTrajectory = {
  sector: string;
  mean: number[];
  lower: number[];
  upper: number[];
};

type ScenarioResponse = {
  horizon_months: number;
  replicates: number;
  sector_employment_trajectory: SectorTrajectory[];
  unemployment_rate: { mean: number[]; lower: number[]; upper: number[] };
  ci: Record<string, string>;
  policy: Record<string, number>;
  disclaimer: string;
};

const PALETTE = [
  "#0070f3", "#e00", "#0a0", "#a60", "#9333ea", "#0e7490",
  "#f59e0b", "#db2777", "#16a34a", "#2563eb", "#65a30d", "#7c3aed",
];

export default function Home() {
  const [horizon, setHorizon] = useState(24);
  const [replicates, setReplicates] = useState(20);
  const [trainingSubsidy, setTrainingSubsidy] = useState(0.0);
  const [hiringIct, setHiringIct] = useState(0.0);
  const [hiringHealth, setHiringHealth] = useState(0.0);
  const [aiDisplacement, setAiDisplacement] = useState(0.0);
  const [data, setData] = useState<ScenarioResponse | null>(null);
  const [loading, setLoading] = useState(false);

  async function run() {
    setLoading(true);
    const res = await fetch(`${API}/simulate`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        horizon_months: horizon,
        replicates: replicates,
        training_subsidy: trainingSubsidy,
        hiring_quota_ict: hiringIct,
        hiring_quota_health: hiringHealth,
        ai_displacement_rate: aiDisplacement,
      }),
    });
    setData(await res.json());
    setLoading(false);
  }

  return (
    <main className="min-h-screen p-8 max-w-5xl mx-auto">
      <h1 className="text-3xl font-bold">Vision-2030 Labor-Market Simulator</h1>
      <p className="opacity-70 mb-6">
        Pull the levers, get sector employment trajectories with 95% confidence bands.
      </p>

      <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
        <Slider label="Horizon (months)" value={horizon} setValue={setHorizon} min={1} max={120} step={1} />
        <Slider label="Replicates" value={replicates} setValue={setReplicates} min={1} max={100} step={1} />
        <Slider label="Training subsidy" value={trainingSubsidy} setValue={setTrainingSubsidy} min={0} max={0.5} step={0.01} />
        <Slider label="Hiring quota — ICT" value={hiringIct} setValue={setHiringIct} min={0} max={0.5} step={0.01} />
        <Slider label="Hiring quota — Healthcare" value={hiringHealth} setValue={setHiringHealth} min={0} max={0.5} step={0.01} />
        <Slider label="AI displacement rate" value={aiDisplacement} setValue={setAiDisplacement} min={0} max={0.5} step={0.005} />
      </div>

      <button
        onClick={run}
        disabled={loading}
        className="mt-6 rounded-xl px-4 py-2 bg-black text-white disabled:opacity-50"
      >
        {loading ? "Simulating..." : "Run scenario"}
      </button>

      {data && (
        <>
          <section className="mt-8">
            <h2 className="text-xl font-semibold mb-3">Unemployment rate over horizon</h2>
            <SingleSeries
              mean={data.unemployment_rate.mean}
              lower={data.unemployment_rate.lower}
              upper={data.unemployment_rate.upper}
              color="#111"
            />
          </section>

          <section className="mt-10">
            <h2 className="text-xl font-semibold mb-3">Sector employment trajectories (mean)</h2>
            <MultiSeries data={data.sector_employment_trajectory} />
          </section>

          <p className="mt-6 text-xs opacity-60 italic">{data.disclaimer}</p>
        </>
      )}
    </main>
  );
}

function Slider({
  label,
  value,
  setValue,
  min,
  max,
  step,
}: {
  label: string;
  value: number;
  setValue: (v: number) => void;
  min: number;
  max: number;
  step: number;
}) {
  return (
    <label className="block">
      <div className="text-xs uppercase opacity-60">{label}</div>
      <div className="flex items-center gap-2 mt-1">
        <input
          type="range"
          min={min}
          max={max}
          step={step}
          value={value}
          onChange={(e) => setValue(Number(e.target.value))}
          className="flex-1"
        />
        <span className="text-sm w-14 text-right tabular-nums">{value}</span>
      </div>
    </label>
  );
}

function SingleSeries({
  mean,
  lower,
  upper,
  color,
}: {
  mean: number[];
  lower: number[];
  upper: number[];
  color: string;
}) {
  if (!mean.length) return null;
  const w = 700;
  const h = 220;
  const maxV = Math.max(...upper, ...mean, 0.001);
  const dx = (i: number) => (i / Math.max(mean.length - 1, 1)) * (w - 40) + 30;
  const dy = (v: number) => h - 20 - (v / maxV) * (h - 40);
  const meanPath = mean.map((v, i) => `${i === 0 ? "M" : "L"} ${dx(i)} ${dy(v)}`).join(" ");
  const bandPath =
    upper.map((v, i) => `${i === 0 ? "M" : "L"} ${dx(i)} ${dy(v)}`).join(" ") +
    " " +
    lower
      .map((v, i) => `L ${dx(lower.length - 1 - i)} ${dy(lower[lower.length - 1 - i])}`)
      .join(" ") +
    " Z";
  return (
    <svg viewBox={`0 0 ${w} ${h}`} className="w-full">
      <path d={bandPath} fill={color} fillOpacity={0.12} stroke="none" />
      <path d={meanPath} fill="none" stroke={color} strokeWidth={1.6} />
    </svg>
  );
}

function MultiSeries({ data }: { data: SectorTrajectory[] }) {
  if (!data?.length) return null;
  const w = 700;
  const h = 240;
  const horizon = data[0].mean.length;
  const maxV = Math.max(...data.flatMap((d) => d.mean), 1);
  const dx = (i: number) => (i / Math.max(horizon - 1, 1)) * (w - 40) + 30;
  const dy = (v: number) => h - 20 - (v / maxV) * (h - 40);

  return (
    <>
      <svg viewBox={`0 0 ${w} ${h}`} className="w-full">
        {data.map((s, idx) => {
          const path = s.mean.map((v, i) => `${i === 0 ? "M" : "L"} ${dx(i)} ${dy(v)}`).join(" ");
          return <path key={s.sector} d={path} fill="none" stroke={PALETTE[idx % PALETTE.length]} strokeWidth={1.4} />;
        })}
      </svg>
      <div className="mt-2 grid grid-cols-2 md:grid-cols-3 gap-1 text-xs opacity-70">
        {data.map((s, idx) => (
          <div key={s.sector} className="flex items-center gap-2">
            <span
              className="inline-block w-3 h-3 rounded-sm"
              style={{ backgroundColor: PALETTE[idx % PALETTE.length] }}
            />
            <span>{s.sector}</span>
          </div>
        ))}
      </div>
    </>
  );
}
