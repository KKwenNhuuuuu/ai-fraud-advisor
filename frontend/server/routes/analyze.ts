import { RequestHandler } from "express";
import { classify, InputKind, RiskResult } from "../../types/fraud";

export interface AnalyzeRequestBody {
  inputType: InputKind;
  content: string;
}

export const handleAnalyze: RequestHandler = (req, res) => {
  const { inputType = "text", content = "" } = req.body as AnalyzeRequestBody;

  if (!content) {
    res.status(400).json({ error: "Content is required for analysis" });
    return;
  }

  const result: RiskResult = classify(content, inputType);
  res.status(200).json(result);
};

