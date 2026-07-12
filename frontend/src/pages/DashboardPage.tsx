import { useMemo } from "react";
import { useSelector } from "react-redux";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Bot,
  CalendarDays,
  ClipboardCheck,
  Sparkles,
} from "lucide-react";
import type { RootState } from "../store";

export default function DashboardPage() {
  const records = useSelector((state: RootState) => state.interaction.records);

  const summary = useMemo(() => {
    const total = records.length;
    const positive = records.filter(
      (item) => item.doctorSentiment === "Positive",
    ).length;
    return { total, positive };
  }, [records]);

  return (
    <div className="space-y-8">
      <section className="rounded-3xl border border-white/10 bg-slate-900/80 p-8 shadow-soft">
        <div className="flex flex-col gap-6 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <div className="mb-4 inline-flex items-center gap-2 rounded-full border border-blue-400/20 bg-blue-500/10 px-3 py-1 text-sm text-blue-300">
              <Sparkles size={16} />
              Telemedicine field execution
            </div>
            <h1 className="text-3xl font-semibold tracking-tight sm:text-4xl">
              Log interactions with clinical precision and AI acceleration.
            </h1>
            <p className="mt-4 text-lg text-slate-400">
              Capture insights from structured forms or a conversational
              assistant and turn them into trusted telemedicine records
              instantly.
            </p>
          </div>
          <Link
            to="/interaction"
            className="inline-flex items-center justify-center gap-2 rounded-2xl bg-blue-500 px-5 py-3 font-medium text-white transition hover:bg-blue-400"
          >
            New interaction <ArrowRight size={18} />
          </Link>
        </div>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-5">
          <div className="flex items-center gap-3 text-slate-400">
            <ClipboardCheck size={18} /> Total logged
          </div>
          <p className="mt-3 text-3xl font-semibold">{summary.total}</p>
        </div>
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-5">
          <div className="flex items-center gap-3 text-slate-400">
            <Bot size={18} /> AI-assisted sentiment
          </div>
          <p className="mt-3 text-3xl font-semibold">{summary.positive}</p>
        </div>
        <div className="rounded-3xl border border-white/10 bg-slate-900/70 p-5">
          <div className="flex items-center gap-3 text-slate-400">
            <CalendarDays size={18} /> Upcoming follow-ups
          </div>
          <p className="mt-3 text-3xl font-semibold">
            {records.filter((item) => item.followUp).length}
          </p>
        </div>
      </section>

      <section className="rounded-3xl border border-white/10 bg-slate-900/70 p-6">
        <div className="mb-5 flex items-center justify-between">
          <div>
            <h2 className="text-xl font-semibold">Recent interactions</h2>
            <p className="text-sm text-slate-400">
              A timeline of your latest engagements.
            </p>
          </div>
        </div>
        <div className="space-y-4">
          {records.length === 0 ? (
            <div className="rounded-2xl border border-dashed border-slate-700 bg-slate-950/40 p-8 text-center text-slate-400">
              No interactions yet. Start by logging your first HCP meeting.
            </div>
          ) : (
            records.map((record) => (
              <div
                key={record.id}
                className="rounded-2xl border border-white/10 bg-slate-950/50 p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <p className="font-semibold text-white">
                      {record.doctorName}
                    </p>
                    <p className="text-sm text-slate-400">
                      {record.hospital} • {record.specialization}
                    </p>
                  </div>
                  <div className="rounded-full bg-emerald-500/10 px-3 py-1 text-sm text-emerald-300">
                    {record.doctorSentiment}
                  </div>
                </div>
                <p className="mt-3 text-sm text-slate-400">
                  {record.aiSummary}
                </p>
              </div>
            ))
          )}
        </div>
      </section>
    </div>
  );
}
