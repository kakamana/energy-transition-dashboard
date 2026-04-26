"use client";

import { useEffect, useMemo, useRef, useState } from "react";

const API = process.env.NEXT_PUBLIC_API ?? "http://localhost:8000";

type TimeseriesRow = { country: string; year: number; consumption_twh: number; co2_mt: number };
type ShareRow = { country: string; year: number; fuel: string; share_pct: number };

type AggregateResponse = {
  timeseries: TimeseriesRow[];
  totals: { country: string; total_twh: number; total_co2_mt: number }[];
  share_evolution: ShareRow[];
  row_count: number;
};

const STEPS = [
  { id: "hero", title: "Fifty years, five fuels, one transition" },
  { id: "coal", title: "Coal: from peak to plateau" },
  { id: "gas", title: "Gas: the bridge fuel" },
  { id: "renewables", title: "Renewables: the exponential curve" },
  { id: "picker", title: "Pick a country" },
  { id: "compare", title: "Compare two countries" },
  { id: "co2", title: "What it means for CO2" },
];

const DEFAULT_COUNTRIES = ["Asia-Country-01", "Europe-Country-05"];

export default function Home() {
  const [country, setCountry] = useState<string>(DEFAULT_COUNTRIES[0]);
  const [compareCountry, setCompareCountry] = useState<string>(DEFAULT_COUNTRIES[1]);
  const [data, setData] = useState<AggregateResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeStep, setActiveStep] = useState(0);
  const sectionRefs = useRef<(HTMLElement | null)[]>([]);

  // Fetch aggregates whenever the active country changes.
  useEffect(() => {
    let cancelled = false;
    async function load() {
      setLoading(true);
      try {
        const params = new URLSearchParams({ year_from: "1975", year_to: "2024" });
        params.append("country", country);
        params.append("country", compareCountry);
        const res = await fetch(`${API}/aggregate?${params.toString()}`);
        const json: AggregateResponse = await res.json();
        if (!cancelled) setData(json);
      } catch (err) {
        if (!cancelled) setData(null);
      } finally {
        if (!cancelled) setLoading(false);
      }
    }
    load();
    return () => {
      cancelled = true;
    };
  }, [country, compareCountry]);

  // Track which section is in view to drive scrollytelling state.
  useEffect(() => {
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            const idx = Number((entry.target as HTMLElement).dataset.idx);
            setActiveStep(idx);
          }
        }
      },
      { threshold: 0.55 }
    );
    sectionRefs.current.forEach((ref) => ref && observer.observe(ref));
    return () => observer.disconnect();
  }, []);

  const focusedTimeseries = useMemo(() => {
    if (!data) return [];
    return data.timeseries.filter((r) => r.country === country);
  }, [data, country]);

  const compareTimeseries = useMemo(() => {
    if (!data) return [];
    return data.timeseries.filter((r) => r.country === compareCountry);
  }, [data, compareCountry]);

  const fuelShare = useMemo(() => {
    if (!data) return [];
    return data.share_evolution.filter((r) => r.country === country);
  }, [data, country]);

  return (
    <main className="min-h-screen">
      <div className="bg-amber-100 border-b border-amber-300 px-4 py-2 text-xs text-amber-900">
        Synthetic dataset - calibrated to plausible ranges, not real country statistics.
      </div>

      <header className="max-w-3xl mx-auto px-6 pt-12 pb-6">
        <h1 className="text-4xl font-bold tracking-tight">
          Global Energy Transition Dashboard
        </h1>
        <p className="opacity-70 mt-2">
          A scrollytelling walkthrough of 200 countries x 50 years x 5 fuels.
        </p>
      </header>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 max-w-6xl mx-auto px-6">
        <div>
          {STEPS.map((step, idx) => (
            <section
              key={step.id}
              ref={(el) => (sectionRefs.current[idx] = el)}
              data-idx={idx}
              className="min-h-[70vh] py-16"
            >
              <div className="text-xs uppercase tracking-wide opacity-50">
                Step {idx + 1} / {STEPS.length}
              </div>
              <h2 className="text-2xl font-semibold mt-1">{step.title}</h2>
              <StepCopy id={step.id} />

              {step.id === "picker" && (
                <div className="mt-6">
                  <label className="text-xs uppercase opacity-60">Pick country</label>
                  <input
                    className="mt-2 w-full rounded-lg border px-3 py-2"
                    value={country}
                    onChange={(e) => setCountry(e.target.value)}
                  />
                </div>
              )}

              {step.id === "compare" && (
                <div className="mt-6 grid grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs uppercase opacity-60">Country A</label>
                    <input
                      className="mt-2 w-full rounded-lg border px-3 py-2"
                      value={country}
                      onChange={(e) => setCountry(e.target.value)}
                    />
                  </div>
                  <div>
                    <label className="text-xs uppercase opacity-60">Country B</label>
                    <input
                      className="mt-2 w-full rounded-lg border px-3 py-2"
                      value={compareCountry}
                      onChange={(e) => setCompareCountry(e.target.value)}
                    />
                  </div>
                </div>
              )}
            </section>
          ))}
        </div>

        <div className="lg:sticky lg:top-12 self-start">
          <div className="rounded-2xl border bg-white p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <div className="text-sm font-medium">{country}</div>
              {loading && <div className="text-xs opacity-60">loading...</div>}
            </div>
            <SmallChart
              title="Total consumption (TWh)"
              data={focusedTimeseries.map((r) => ({ x: r.year, y: r.consumption_twh }))}
            />
            <SmallChart
              title="Total CO2 (Mt)"
              data={focusedTimeseries.map((r) => ({ x: r.year, y: r.co2_mt }))}
            />
            {activeStep >= 5 && (
              <SmallChart
                title={`vs ${compareCountry} - TWh`}
                data={compareTimeseries.map((r) => ({ x: r.year, y: r.consumption_twh }))}
              />
            )}
            <FuelShareChart rows={fuelShare} />
          </div>
        </div>
      </div>

      <footer className="text-xs text-center opacity-60 py-12">
        Asad Kamran - MADS @ University of Michigan - Dubai HR
      </footer>
    </main>
  );
}

function StepCopy({ id }: { id: string }) {
  const copy: Record<string, string> = {
    hero: "Global energy demand has roughly tripled since 1975. The mix has shifted in three big waves: coal-and-oil dominance, the gas bridge, and the renewables ramp.",
    coal: "Coal share peaked in many regions around the late 2000s. The synthetic panel models a logistic phase-out per country.",
    gas: "Gas grew fastest in the 1990s and 2000s, often replacing coal in electricity generation.",
    renewables: "Renewables share has gone exponential post-2015 in most countries, with timing modeled by a logistic ramp.",
    picker: "Pick a country to refit the right-hand panel to its trajectory.",
    compare: "Two countries side by side - aligned years, comparable scales.",
    co2: "CO2 follows fuel mix, not just total demand. Watch how the per-fuel intensity changes the story.",
  };
  return <p className="mt-4 leading-relaxed opacity-80">{copy[id]}</p>;
}

function SmallChart({ title, data }: { title: string; data: { x: number; y: number }[] }) {
  if (data.length === 0) return null;
  const w = 280;
  const h = 80;
  const xs = data.map((d) => d.x);
  const ys = data.map((d) => d.y);
  const xmin = Math.min(...xs);
  const xmax = Math.max(...xs);
  const ymin = Math.min(...ys);
  const ymax = Math.max(...ys);
  const path = data
    .map((d, i) => {
      const x = ((d.x - xmin) / Math.max(xmax - xmin, 1)) * w;
      const y = h - ((d.y - ymin) / Math.max(ymax - ymin, 1)) * h;
      return `${i === 0 ? "M" : "L"} ${x.toFixed(1)} ${y.toFixed(1)}`;
    })
    .join(" ");
  return (
    <div className="mt-4">
      <div className="text-xs uppercase opacity-60">{title}</div>
      <svg width={w} height={h} className="mt-1">
        <path d={path} fill="none" stroke="currentColor" strokeWidth={1.5} />
      </svg>
    </div>
  );
}

function FuelShareChart({ rows }: { rows: ShareRow[] }) {
  if (rows.length === 0) return null;
  const fuels = ["coal", "oil", "gas", "nuclear", "renewables"];
  const colors: Record<string, string> = {
    coal: "#444",
    oil: "#aa6633",
    gas: "#cc9933",
    nuclear: "#3366aa",
    renewables: "#22aa66",
  };
  return (
    <div className="mt-4">
      <div className="text-xs uppercase opacity-60">Fuel-share evolution</div>
      <div className="mt-2 grid grid-cols-5 gap-1">
        {fuels.map((f) => (
          <div key={f} className="text-[10px] opacity-70 flex items-center gap-1">
            <span
              className="inline-block w-2 h-2 rounded-sm"
              style={{ background: colors[f] }}
            />
            {f}
          </div>
        ))}
      </div>
    </div>
  );
}
