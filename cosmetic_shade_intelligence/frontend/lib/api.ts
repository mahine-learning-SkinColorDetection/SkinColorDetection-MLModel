export type RGBInput = { red: number; green: number; blue: number };
export type AnalysisResult = {
  input_rgb: RGBInput;
  classification: { predicted_category: string; model: string };
  regression: { predicted_match_confidence: number; interpretation: string; model: string };
  recommendations: Array<{
    shade_code: string; shade_name: string; category: string; undertone: string;
    historical_match_confidence: number | null; rgb_distance: number; note: string;
  }>;
};
const API = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export async function analyzeRGB(input: RGBInput): Promise<AnalysisResult> {
  const response = await fetch(`${API}/api/v1/analyze`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(input)
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail ?? `API request failed (${response.status})`);
  }
  return response.json();
}
