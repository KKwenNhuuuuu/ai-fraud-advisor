import { useState } from "react";
import { cn } from "@/lib/utils";
import type { RiskLevel, RiskResult } from "./data";
import {
  AlertIcon,
  BackIcon,
  CheckIcon,
  CrossIcon,
  ShieldAlertIcon,
  ShieldCheckIcon,
} from "./icons";

const THEME: Record<
  RiskLevel,
  {
    banner: string;
    chip: string;
    accent: string;
    summary: string;
    headingLeading: string;
    headingSize: string;
    flag: "cross" | "alert" | "check";
  }
> = {
  critical: {
    banner: "border-[#7F1D1D] bg-[#381B28]",
    chip: "bg-[#DC2626] text-white",
    accent: "#FCA5A5",
    summary: "text-[#FECACA]",
    headingLeading: "leading-[35px]",
    headingSize: "text-2xl",
    flag: "cross",
  },
  high: {
    banner: "border-[#9A4C2E] bg-[#38251F]",
    chip: "bg-[#EA580C] text-[#0F172A]",
    accent: "#FDBA74",
    summary: "text-[#D7E5E1]",
    headingLeading: "leading-[29px]",
    headingSize: "text-2xl",
    flag: "cross",
  },
  medium: {
    banner: "border-[#79622B] bg-[#332C1A]",
    chip: "bg-[#CA8A04] text-[#0F172A]",
    accent: "#FDE68A",
    summary: "text-[#D7E5E1]",
    headingLeading: "leading-[29px]",
    headingSize: "text-[22px]",
    flag: "alert",
  },
  low: {
    banner: "border-[#25644A] bg-[#153328]",
    chip: "bg-[#16A34A] text-[#0F172A]",
    accent: "#86EFAC",
    summary: "text-[#D7E5E1]",
    headingLeading: "leading-[29px]",
    headingSize: "text-[22px]",
    flag: "check",
  },
};

const FLAG_COLOR: Record<RiskLevel, string> = {
  critical: "#F87171",
  high: "#FDBA74",
  medium: "#FDE68A",
  low: "#86EFAC",
};

interface Props {
  result: RiskResult;
  onBack: () => void;
  onReport: () => void;
}

export default function Result({ result, onBack, onReport }: Props) {
  const t = THEME[result.level];
  const [checked, setChecked] = useState<boolean[]>(() =>
    result.steps.map(() => false),
  );
  const severe = result.level === "critical" || result.level === "high";
  const FlagIcon =
    t.flag === "cross" ? CrossIcon : t.flag === "check" ? CheckIcon : AlertIcon;

  return (
    <div className="flex flex-col pb-6 pt-10">
      <header className="flex items-start gap-3.5">
        <button
          onClick={onBack}
          aria-label="Back to scanner"
          className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-[#1E293B] transition hover:brightness-125"
        >
          <BackIcon size={20} color="#F8FAFC" />
        </button>
        <div>
          <div className="text-xl font-semibold leading-[29px] text-slate-50">
            Analysis result
          </div>
          <div className="text-[11px] leading-4 text-slate-400">
            {result.source} · Just now
          </div>
        </div>
      </header>

      <div className="mt-[22px] flex flex-col gap-4">
        <section
          className={cn(
            "flex flex-col items-start gap-2.5 rounded-[20px] border p-5",
            t.banner,
          )}
        >
          <div
            className={cn(
              "flex h-6 w-[150px] items-center justify-center whitespace-pre rounded-[7px] text-[9px] font-bold",
              t.chip,
            )}
          >
            {result.chip}
          </div>
          <div className="flex items-start gap-3">
            <span className="mt-1 shrink-0">
              {result.level === "low" ? (
                <ShieldCheckIcon size={27} color={t.accent} />
              ) : (
                <AlertIcon size={27} color={t.accent} />
              )}
            </span>
            <h2
              className={cn(
                "whitespace-pre-line font-bold text-slate-50",
                t.headingSize,
                t.headingLeading,
              )}
            >
              {result.headline}
            </h2>
          </div>
          <div
            className="text-[11px] font-bold leading-4"
            style={{ color: t.accent }}
          >
            {result.eyebrow}
          </div>
          <p className={cn("text-xs leading-[17px]", t.summary)}>
            {result.summary}
          </p>
        </section>

        {result.identity && (
          <section className="relative flex flex-col gap-3 rounded-[18px] border-[1.5px] border-[#DC2626] bg-[#2A1926] p-[18px]">
            <div className="flex items-start gap-3">
              <span className="mt-1.5 shrink-0">
                <ShieldAlertIcon size={22} color="#FCA5A5" />
              </span>
              <div className="whitespace-pre-line text-xs font-bold leading-[17px] text-[#FCA5A5]">
                {result.identity.title}
              </div>
            </div>
            <p className="text-[13px] leading-[19px] text-[#F1CBD0]">
              {result.identity.body}
            </p>
            <div
              aria-hidden="true"
              className="pointer-events-none absolute -inset-px animate-pulse rounded-[18px] border-[1.5px] border-[#F87171]"
            />
          </section>
        )}

        <section className="flex flex-col gap-4 rounded-[18px] bg-[#1E293B] p-[18px]">
          <h3 className="text-[17px] font-semibold leading-[25px] text-slate-50">
            {result.evidenceTitle}
          </h3>
          {result.flags.map((f) => (
            <div key={f} className="flex items-start gap-2.5">
              <span className="shrink-0">
                <FlagIcon size={17} color={FLAG_COLOR[result.level]} />
              </span>
              <p className="flex-1 text-[13px] leading-[19px] text-[#DDE5EF]">
                {f}
              </p>
            </div>
          ))}
        </section>

        <section className="flex flex-col gap-[14px]">
          <h3 className="text-xl font-semibold leading-[29px] text-slate-50">
            {result.stepsTitle}
          </h3>
          <p className="text-[11px] leading-4 text-slate-400">
            {result.stepsSub}
          </p>
          {result.steps.map((s, i) => (
            <button
              key={s}
              role="checkbox"
              aria-checked={checked[i]}
              onClick={() =>
                setChecked((c) => c.map((v, j) => (j === i ? !v : v)))
              }
              className="flex w-full items-start gap-3 rounded-xl bg-[#152136] px-3.5 py-3 text-left"
            >
              <span
                className={cn(
                  "mt-0 flex size-5 shrink-0 items-center justify-center rounded-[5px] border transition",
                  checked[i]
                    ? "border-[#34D399] bg-[#34D399]"
                    : "border-[#64748B]",
                )}
              >
                {checked[i] && <CheckIcon size={14} color="#0F172A" />}
              </span>
              <span
                className={cn(
                  "flex-1 text-xs leading-[17px] text-slate-200",
                  checked[i] && "text-slate-400 line-through",
                )}
              >
                {s}
              </span>
            </button>
          ))}
        </section>
      </div>

      <div className="mt-6 flex flex-col">
        <button
          onClick={onReport}
          className={cn(
            "flex h-[52px] w-full items-center justify-center gap-2.5 rounded-[13px] text-sm font-semibold transition hover:brightness-110",
            severe
              ? "bg-[#DC2626] text-white"
              : "border border-slate-600 bg-[#1E293B] text-slate-300",
          )}
        >
          <AlertIcon size={20} color={severe ? "#fff" : "#94A3B8"} />
          Report Fraud
        </button>
        <p className="mt-[9px] text-center text-[10px] leading-[15px] text-slate-400">
          Help protect others in the community.
        </p>
        <button
          onClick={onBack}
          className={cn(
            "mt-3 h-11 w-full rounded-xl text-[13px] font-semibold transition hover:brightness-110",
            result.level === "low"
              ? "bg-[#34D399] text-[#0F172A]"
              : "border border-slate-700 bg-[#1E293B] text-slate-50",
          )}
        >
          Scan Another
        </button>
      </div>
    </div>
  );
}
