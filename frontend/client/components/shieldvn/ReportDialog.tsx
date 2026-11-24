import { useEffect } from "react";

interface Props {
  onSave: () => void;
  onCancel: () => void;
}

export default function ReportDialog({ onSave, onCancel }: Props) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onCancel();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onCancel]);

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-[rgba(7,15,32,0.89)] px-6"
      onClick={onCancel}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="report-title"
        onClick={(e) => e.stopPropagation()}
        className="flex w-full max-w-[364px] flex-col overflow-hidden rounded-3xl border border-slate-700 bg-[#152136] pb-[13px] pt-[26px]"
      >
        <div className="px-6">
          <div className="text-[10px] font-semibold leading-[15px] text-[#5EEAD4]">
            COMMUNITY SAFETY
          </div>
          <h2
            id="report-title"
            className="mt-[16px] text-[25px] font-bold leading-[38px] text-slate-50"
          >
            Share a fraud report
          </h2>
          <p className="mt-2 text-sm leading-[21px] text-slate-300">
            Help warn others about a suspicious sender or link.
          </p>
          <div className="mt-5 rounded-[14px] bg-[#0F172A] p-4">
            <div className="text-[13px] font-semibold leading-5 text-slate-50">
              Share signals, not personal data.
            </div>
            <p className="mt-2 text-xs leading-[18px] text-slate-400">
              Include the suspicious link and red flags. Never include ID
              images, account details, or OTPs.
            </p>
          </div>
          <button
            onClick={onSave}
            className="mt-7 h-[50px] w-full rounded-xl bg-[#34D399] text-sm font-bold text-[#0F172A] transition hover:brightness-110"
          >
            Save report
          </button>
        </div>
        <button
          onClick={onCancel}
          className="mt-4 h-5 text-center text-[13px] font-medium leading-5 text-slate-300 hover:text-white"
        >
          Cancel
        </button>
        <div className="mt-[26px] text-center text-[9px] font-medium leading-[14px] text-slate-400">
          PROTOTYPE PREVIEW · NO DATA IS SUBMITTED
        </div>
      </div>
    </div>
  );
}
