import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useDispatch } from "react-redux";
import { useState } from "react";
import { Bot, CheckCircle2, MessageSquare, Sparkles } from "lucide-react";
import type { AppDispatch } from "../store";
import {
  addRecord,
  resetDraft,
  setDraft,
} from "../features/interaction/interactionSlice";

const formSchema = z.object({
  doctorName: z.string().min(2, "Doctor name is required"),
  specialization: z.string().min(2, "Specialization is required"),
  hospital: z.string().min(2, "Hospital is required"),
  meetingType: z.string().min(2, "Meeting type is required"),
  meetingDate: z.string().min(2, "Meeting date is required"),
  meetingTime: z.string().min(2, "Meeting time is required"),
  discussionTopics: z.string().default(""),
  productsDiscussed: z.string().default(""),
  samplesDistributed: z.string().default(""),
  materialsShared: z.string().default(""),
  doctorSentiment: z.string().default("Neutral"),
  outcome: z.string().default(""),
  followUp: z.string().default(""),
  notes: z.string().default(""),
});

type FormValues = z.infer<typeof formSchema>;

const defaultValues: FormValues = {
  doctorName: "",
  specialization: "",
  hospital: "",
  meetingType: "",
  meetingDate: "",
  meetingTime: "",
  discussionTopics: "",
  productsDiscussed: "",
  samplesDistributed: "",
  materialsShared: "",
  doctorSentiment: "Neutral",
  outcome: "",
  followUp: "",
  notes: "",
};

export default function LogInteractionPage() {
  const dispatch = useDispatch<AppDispatch>();
  const [aiSummary, setAiSummary] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);

  const {
    register,
    handleSubmit,
    reset,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(formSchema),
    defaultValues,
  });

  const onSubmit = (values: FormValues) => {
    const record = {
      id: crypto.randomUUID(),
      doctorName: values.doctorName,
      specialization: values.specialization,
      hospital: values.hospital,
      meetingType: values.meetingType,
      meetingDate: values.meetingDate,
      meetingTime: values.meetingTime,
      discussionTopics: values.discussionTopics
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
      productsDiscussed: values.productsDiscussed
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
      samplesDistributed: values.samplesDistributed
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
      materialsShared: values.materialsShared
        .split(",")
        .map((item) => item.trim())
        .filter(Boolean),
      doctorSentiment: values.doctorSentiment,
      outcome: values.outcome,
      followUp: values.followUp,
      notes: values.notes,
      aiSummary:
        aiSummary ||
        `Meeting with ${values.doctorName} was ${values.doctorSentiment.toLowerCase()} and covered ${values.discussionTopics || "key therapeutic topics"}.`,
      createdAt: new Date().toISOString(),
    };
    dispatch(addRecord(record));
    dispatch(setDraft(record));
    reset(defaultValues);
    setAiSummary("");
  };

  const handleAiAssist = () => {
    setIsGenerating(true);
    setTimeout(() => {
      const suggestion =
        "The doctor showed a positive interest in data-backed treatment options, suggesting a follow-up on clinical studies within the next 7 days.";
      setAiSummary(suggestion);
      setIsGenerating(false);
    }, 800);
  };

  return (
    <div className="grid gap-8 xl:grid-cols-[1.15fr_0.85fr]">
      <form
        onSubmit={handleSubmit(onSubmit)}
        className="space-y-6 rounded-3xl border border-white/10 bg-slate-900/80 p-6 shadow-soft"
      >
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm uppercase tracking-[0.3em] text-blue-300">
              Interaction capture
            </p>
            <h1 className="mt-2 text-2xl font-semibold">Log HCP interaction</h1>
          </div>
          <button
            type="button"
            onClick={() => dispatch(resetDraft())}
            className="rounded-full border border-white/10 px-3 py-1 text-sm text-slate-300"
          >
            Clear
          </button>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Doctor name
            </label>
            <input
              {...register("doctorName")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
            {errors.doctorName && (
              <p className="mt-2 text-sm text-rose-400">
                {errors.doctorName.message}
              </p>
            )}
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Specialization
            </label>
            <input
              {...register("specialization")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Hospital
            </label>
            <input
              {...register("hospital")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Meeting type
            </label>
            <input
              {...register("meetingType")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Meeting date
            </label>
            <input
              type="date"
              {...register("meetingDate")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Meeting time
            </label>
            <input
              type="time"
              {...register("meetingTime")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Discussion topics
            </label>
            <textarea
              {...register("discussionTopics")}
              rows={3}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Products discussed
            </label>
            <textarea
              {...register("productsDiscussed")}
              rows={3}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Samples distributed
            </label>
            <textarea
              {...register("samplesDistributed")}
              rows={3}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Materials shared
            </label>
            <textarea
              {...register("materialsShared")}
              rows={3}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div>
            <label className="mb-2 block text-sm text-slate-300">
              Doctor sentiment
            </label>
            <select
              {...register("doctorSentiment")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            >
              <option value="Positive">Positive</option>
              <option value="Neutral">Neutral</option>
              <option value="Negative">Negative</option>
            </select>
          </div>
          <div>
            <label className="mb-2 block text-sm text-slate-300">Outcome</label>
            <input
              {...register("outcome")}
              className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
            />
          </div>
        </div>

        <div>
          <label className="mb-2 block text-sm text-slate-300">Follow-up</label>
          <input
            {...register("followUp")}
            className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
          />
        </div>
        <div>
          <label className="mb-2 block text-sm text-slate-300">Notes</label>
          <textarea
            {...register("notes")}
            rows={4}
            className="w-full rounded-2xl border border-white/10 bg-slate-950/70 px-4 py-3"
          />
        </div>

        <div className="flex flex-wrap gap-3">
          <button
            type="submit"
            className="rounded-2xl bg-blue-500 px-5 py-3 font-medium text-white transition hover:bg-blue-400"
          >
            Save interaction
          </button>
          <button
            type="button"
            onClick={handleAiAssist}
            className="rounded-2xl border border-blue-400/30 bg-blue-500/10 px-5 py-3 font-medium text-blue-300 transition hover:bg-blue-500/20"
          >
            <span className="inline-flex items-center gap-2">
              <Bot size={16} /> Generate AI insight
            </span>
          </button>
        </div>
      </form>

      <aside className="space-y-6">
        <div className="rounded-3xl border border-white/10 bg-slate-900/80 p-6 shadow-soft">
          <div className="flex items-center gap-2 text-blue-300">
            <Sparkles size={18} /> AI suggestions panel
          </div>
          <div className="mt-4 rounded-2xl border border-blue-400/20 bg-blue-500/10 p-4 text-sm text-slate-300">
            {isGenerating
              ? "Generating AI suggestions..."
              : aiSummary ||
                "AI suggestions will appear here based on the interaction context."}
          </div>
          <div className="mt-4 space-y-2 text-sm text-slate-400">
            <div className="flex items-center gap-2">
              <CheckCircle2 size={16} /> Recommended follow-up: 7 days
            </div>
            <div className="flex items-center gap-2">
              <MessageSquare size={16} /> Suggested email draft ready
            </div>
          </div>
        </div>

        <div className="rounded-3xl border border-white/10 bg-slate-900/80 p-6 shadow-soft">
          <h2 className="text-lg font-semibold">Interaction timeline</h2>
          <div className="mt-5 space-y-4 text-sm text-slate-400">
            <div className="rounded-2xl border border-white/10 bg-slate-950/40 p-4">
              <p className="font-medium text-white">Captured</p>
              <p className="mt-1">
                Structured event recorded with AI-generated summary.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-950/40 p-4">
              <p className="font-medium text-white">Validated</p>
              <p className="mt-1">
                Record is normalized for downstream telemedicine workflows.
              </p>
            </div>
            <div className="rounded-2xl border border-white/10 bg-slate-950/40 p-4">
              <p className="font-medium text-white">Follow-up</p>
              <p className="mt-1">
                Proactive actions are queued for account management.
              </p>
            </div>
          </div>
        </div>
      </aside>
    </div>
  );
}
