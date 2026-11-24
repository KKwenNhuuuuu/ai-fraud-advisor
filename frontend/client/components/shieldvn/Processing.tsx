import { useEffect, useState } from "react";
import { ShieldCheckIcon } from "./icons";

const MESSAGES = [
  "OCR extracting text from image...",
  "Checking Identity Theft indicators...",
  "Generating AI Agent recommendations...",
];

export default function Processing({ onDone }: { onDone: () => void }) {
  const [step, setStep] = useState(0);

  useEffect(() => {
    const t = setInterval(() => setStep((s) => s + 1), 900);
    return () => clearInterval(t);
  }, []);

  useEffect(() => {
    if (step >= MESSAGES.length) onDone();
  }, [step, onDone]);

  const progress = Math.min(100, ((step + 1) / MESSAGES.length) * 100 - 6);

  return (
    <div
      role="status"
      aria-live="polite"
      className="fixed inset-0 z-50 flex items-center justify-center bg-[rgba(7,15,32,0.89)] px-6"
    >
      <div className="flex w-full max-w-[364px] flex-col items-center rounded-[26px] border border-[#245162] bg-[#111F33] px-6 pb-[25px] pt-[23px]">
        <div className="flex h-[26px] w-[122px] items-center justify-center rounded-[13px] bg-[#103C3D] text-[9px] font-semibold text-[#5EEAD4]">
          AI ANALYSIS LIVE
        </div>

        <div className="relative mt-[19px] size-[220px]">
          {[
            [200, 10, 0.2],
            [146, 37, 0.27],
            [88, 66, 0.34],
          ].map(([s, o, a]) => (
            <div
              key={s}
              className="absolute rounded-full"
              style={{
                width: s,
                height: s,
                left: o,
                top: o,
                background: "rgba(34,211,238,0.025)",
                border: `1px solid rgba(34,211,238,${a})`,
              }}
            />
          ))}
          <div className="absolute left-[9px] top-[109px] h-px w-[202px] bg-[#164452]" />
          <div className="absolute left-[109px] top-[9px] h-[202px] w-px bg-[#164452]" />
          <div className="absolute inset-0 animate-[spin_2.4s_linear_infinite]">
            <div className="absolute left-[109px] top-[32px] h-[78px] w-0.5 bg-[#34D399]" />
          </div>
          <div className="absolute left-[82px] top-[82px] flex size-14 items-center justify-center rounded-[18px] bg-[#103F43]">
            <ShieldCheckIcon size={28} color="#5EEAD4" />
          </div>
          {[
            [52, 74, "0s"],
            [162, 142, "0.5s"],
            [148, 49, "1s"],
          ].map(([l, t, d]) => (
            <span
              key={`${l}-${t}`}
              className="absolute size-1.5 animate-pulse rounded-full bg-[#34D399]"
              style={{ left: l, top: t, animationDelay: d as string }}
            />
          ))}
        </div>

        <div className="mt-1 text-center text-[22px] font-semibold leading-8 text-slate-50">
          Checking every signal
        </div>
        <div className="mt-[11px] h-[17px] text-center text-xs leading-[17px] text-[#5EEAD4]">
          {MESSAGES[Math.min(step, MESSAGES.length - 1)]}
        </div>

        <div className="mt-[31px] h-1 w-full overflow-hidden rounded-sm bg-[#273B50]">
          <div
            className="h-full rounded-sm bg-[#34D399] transition-[width] duration-700 ease-out"
            style={{ width: `${progress}%` }}
          />
        </div>
        <div className="mt-[21px] text-center text-[10px] leading-[15px] text-slate-400">
          Stay here. Your results are on the way.
        </div>
      </div>
    </div>
  );
}
