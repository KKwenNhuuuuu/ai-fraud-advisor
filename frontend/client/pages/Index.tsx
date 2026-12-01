import { useCallback, useState } from "react";
import { toast } from "sonner";
import Scanner from "@/components/shieldvn/Scanner";
import Processing from "@/components/shieldvn/Processing";
import Result from "@/components/shieldvn/Result";
import ReportDialog from "@/components/shieldvn/ReportDialog";
import {
  CLIPBOARD_TEXT,
  classify,
  type InputKind,
  type RiskResult,
  type Sample,
} from "@/components/shieldvn/data";
import { analyzeContent } from "../../services/api";

export default function Index() {
  const [text, setText] = useState("");
  const [pending, setPending] = useState<RiskResult | null>(null);
  const [result, setResult] = useState<RiskResult | null>(null);
  const [reporting, setReporting] = useState(false);

  const start = async (input: string, kind: InputKind) => {
    // Initialize loading state with heuristic fallback preview
    const fallback = classify(input, kind);
    setPending(fallback);

    try {
      // Call live FastAPI / Cloud backend
      const liveResult = await analyzeContent(kind, input);
      setPending(liveResult);
    } catch (err) {
      console.info("[Web API] Failed to reach live backend, keeping on-device result", err);
    }
  };

  const finish = useCallback(() => {
    setPending((p) => {
      if (p) setResult(p);
      return null;
    });
    window.scrollTo({ top: 0 });
  }, []);

  const onAnalyze = () => {
    if (!text.trim()) {
      toast("Paste a message, link, or phone number to check first.");
      return;
    }
    start(text, "text");
  };

  const onSample = (s: Sample) => {
    setText(s.text);
    // Fill text into input box, wait for user to press analyze
  };

  const back = () => {
    setResult(null);
    window.scrollTo({ top: 0 });
  };

  return (
    <div className="flex min-h-screen justify-center bg-[#0B1220] sm:py-6">
      <main className="w-full max-w-[412px] bg-[#0F172A] px-6 text-slate-50 sm:rounded-[32px] sm:border sm:border-slate-800">
        {result ? (
          <Result
            key={`${result.level}-${result.source}`}
            result={result}
            onBack={back}
            onReport={() => setReporting(true)}
          />
        ) : (
          <Scanner
            value={text}
            onChange={setText}
            onAnalyze={onAnalyze}
            onAnalyzeClipboard={() => {
              setText(CLIPBOARD_TEXT);
              start(CLIPBOARD_TEXT, "text");
            }}
            onQr={() => start("", "qr")}
            onImage={() => start("", "image")}
            onSample={onSample}
          />
        )}
      </main>
      {pending && <Processing onDone={finish} />}
      {reporting && (
        <ReportDialog
          onCancel={() => setReporting(false)}
          onSave={() => {
            setReporting(false);
            toast("Report saved (prototype — nothing was submitted).");
          }}
        />
      )}
    </div>
  );
}
