import { useRef } from "react";
import { toast } from "sonner";
import {
  BoltIcon,
  ClipboardIcon,
  ImageIcon,
  LinkIcon,
  LockIcon,
  QrIcon,
  ShieldCheckIcon,
} from "./icons";
import { CLIPBOARD_LINK, SAMPLES, type Sample } from "./data";

interface Props {
  value: string;
  onChange: (v: string) => void;
  onAnalyze: () => void;
  onAnalyzeClipboard: () => void;
  onQr: () => void;
  onImage: (file: File) => void;
  onSample: (s: Sample) => void;
}

export default function Scanner({
  value,
  onChange,
  onAnalyze,
  onAnalyzeClipboard,
  onQr,
  onImage,
  onSample,
}: Props) {
  const fileRef = useRef<HTMLInputElement>(null);

  const paste = async () => {
    try {
      onChange(await navigator.clipboard.readText());
    } catch {
      toast("Clipboard access was blocked. Paste manually instead.");
    }
  };

  return (
    <div className="flex flex-col pb-[18px] pt-10">
      <header className="flex h-12 items-start justify-between">
        <div className="flex items-start gap-[11px]">
          <div className="flex size-11 items-center justify-center rounded-[14px] bg-[#123C43]">
            <ShieldCheckIcon size={24} color="#34D399" />
          </div>
          <div className="pt-px">
            <div className="text-[23px] font-bold leading-[33px] text-slate-50">
              ShieldVn
            </div>
            <div className="-mt-0.5 text-[9px] font-semibold leading-[13px] text-slate-400">
              YOUR AI FRAUD ADVISOR
            </div>
          </div>
        </div>
        <div className="mt-1.5 flex h-[30px] items-center gap-[7px] rounded-[15px] bg-[#103431] px-2.5">
          <span className="size-1.5 rounded-full bg-[#34D399]" />
          <span className="text-[10px] font-medium leading-[15px] text-[#34D399]">
            AI Agent Active
          </span>
        </div>
      </header>

      <h1 className="mt-9 text-[34px] font-bold leading-[39px] text-slate-50">
        Pause. Check.
        <br />
        Stay protected.
      </h1>
      <p className="mt-[11px] text-sm leading-5 text-slate-400">
        One scan. A safer next step.
      </p>

      <section className="mt-6 rounded-[18px] border border-[#716536] bg-[#252B30] p-4">
        <div className="flex items-center gap-2.5">
          <LinkIcon size={18} color="#FDE68A" />
          <span className="text-[10px] font-semibold leading-[15px] text-[#FDE68A]">
            LINK DETECTED IN CLIPBOARD
          </span>
        </div>
        <div className="mt-[11px] truncate text-xs font-medium leading-[17px] text-slate-50">
          {CLIPBOARD_LINK}
        </div>
        <div className="mt-3 flex items-center gap-5">
          <button
            onClick={onAnalyzeClipboard}
            className="flex h-[25px] shrink-0 items-center justify-center gap-[1px] rounded-lg bg-[#3F3C28] px-2.5 transition hover:brightness-125"
          >
            <span className="w-[100px] text-[11px] font-semibold leading-4 text-[#FDE68A]">
              Analyze Now
            </span>
            <BoltIcon size={14} color="#FDE68A" />
          </button>
          <span className="text-[10px] leading-[15px] text-slate-400">
            Check before you tap
          </span>
        </div>
      </section>

      <section className="mt-5 rounded-[22px] border border-slate-700 bg-[#152136] px-4 pb-[17px] pt-5">
        <div className="px-0.5 text-[10px] font-semibold leading-[15px] text-slate-400">
          WHAT WOULD YOU LIKE TO CHECK?
        </div>
        <div className="relative mt-3 h-[133px] rounded-xl bg-[#0F172A]">
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            placeholder="Paste SMS, chat logs, phone numbers, or suspicious links here..."
            aria-label="Content to check"
            className="h-full w-full resize-none bg-transparent px-3.5 pb-11 pt-3.5 text-[13px] leading-5 text-slate-50 outline-none placeholder:text-slate-400"
          />
          <button
            onClick={() => onChange("")}
            className="absolute bottom-[12px] left-3.5 text-[11px] font-medium leading-4 text-slate-400 hover:text-slate-200"
          >
            Clear
          </button>
          <button
            onClick={paste}
            className="absolute bottom-2 right-3.5 flex h-[29px] w-[176px] items-center gap-[7px] rounded-[7px] bg-[#203247] pl-2.5 text-[11px] font-semibold text-[#22D3EE] transition hover:brightness-125"
          >
            <ClipboardIcon size={15} color="#22D3EE" />
            Paste from Clipboard
          </button>
        </div>

        <div className="mt-3.5 grid h-[82px] grid-cols-[1fr_1px_1fr] items-center rounded-xl border border-dashed border-slate-600">
          <button
            onClick={onQr}
            className="flex h-full flex-col items-center justify-center gap-2.5 text-[11px] font-medium leading-4 text-slate-50"
          >
            <QrIcon size={24} color="#22D3EE" />
            Scan / QR Code
          </button>
          <div className="h-12 w-px bg-slate-700" />
          <button
            onClick={() => fileRef.current?.click()}
            className="flex h-full flex-col items-center justify-center gap-2.5 text-[11px] font-medium leading-4 text-slate-50"
          >
            <ImageIcon size={24} color="#22D3EE" />
            Upload Screenshot
          </button>
          <input
            ref={fileRef}
            type="file"
            accept="image/*"
            hidden
            onChange={(e) => {
              const f = e.target.files?.[0];
              if (f) onImage(f);
              e.target.value = "";
            }}
          />
        </div>

        <button
          onClick={onAnalyze}
          className="mt-4 flex h-[55px] w-full items-center justify-center gap-3 rounded-[13px] bg-gradient-to-r from-[#34D399] to-[#22D3EE] text-[13px] font-bold text-[#0F172A] transition hover:brightness-110 active:scale-[0.99]"
        >
          <ShieldCheckIcon size={21} color="#0F172A" />
          ANALYZE RISK NOW
        </button>
      </section>

      <div className="mt-[25px] text-[10px] font-semibold leading-[15px] text-slate-400">
        TRY A SAMPLE
      </div>
      <div className="-mx-6 mt-2.5 flex gap-2 overflow-x-auto px-6 pb-[3px] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
        {SAMPLES.map((s) => (
          <button
            key={s.label}
            onClick={() => onSample(s)}
            className="h-9 shrink-0 whitespace-nowrap rounded-[18px] border border-slate-700 bg-[#1E293B] px-3 text-[10px] font-medium text-slate-50 transition hover:border-slate-500"
          >
            {s.label}
          </button>
        ))}
      </div>

      <footer className="mt-8 flex flex-col items-center gap-2.5">
        <div className="flex items-center gap-[7px] text-[11px] leading-4 text-slate-400">
          <LockIcon size={15} color="#94A3B8" />
          Private by design. Powered by AI.
        </div>
        <div className="text-center text-[10px] leading-[15px] text-[#71839C]">
          AI can make mistakes. Always verify with your bank.
        </div>
      </footer>
    </div>
  );
}
