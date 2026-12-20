'use client';
import { useEffect, useState } from "react";
import { analyzeRGB, type AnalysisResult } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
export default function ResultsPage() {
  const [result,setResult] = useState<AnalysisResult|null>(null);
  const [error,setError] = useState("");
  const [loading,setLoading] = useState(true);
  useEffect(()=>{
    const params = new URLSearchParams(window.location.search);
    const input = {red:Number(params.get("red")),green:Number(params.get("green")),blue:Number(params.get("blue"))};
    if (![input.red,input.green,input.blue].every(v=>Number.isInteger(v)&&v>=0&&v<=255)) { setError("Missing or invalid RGB values. Return to analysis.");setLoading(false);return; }
    analyzeRGB(input).then(setResult).catch(e=>setError(e.message ?? "Unable to contact the API.")).finally(()=>setLoading(false));
  },[]);
  if (loading) return <main className="mx-auto max-w-4xl px-6 py-16">Running both ML models...</main>;
  if (error) return <main className="mx-auto max-w-4xl px-6 py-16"><p className="text-red-700">{error}</p><a className="mt-4 inline-block underline" href="/analyze">Back to input</a></main>;
  if (!result) return null;
  return <main className="mx-auto max-w-5xl px-6 py-12">
    <h1 className="text-3xl font-bold">Your shade analysis</h1>
    <p className="mt-2 text-stone-600">Input RGB: {result.input_rgb.red}, {result.input_rgb.green}, {result.input_rgb.blue}</p>
    <div className="mt-8 grid gap-4 md:grid-cols-2">
      <Card><CardHeader><CardTitle>Classification</CardTitle></CardHeader><CardContent><p className="text-3xl font-bold">{result.classification.predicted_category}</p><p className="mt-2 text-sm text-stone-500">Model: {result.classification.model}</p></CardContent></Card>
      <Card><CardHeader><CardTitle>Regression</CardTitle></CardHeader><CardContent><p className="text-3xl font-bold">{result.regression.predicted_match_confidence.toFixed(1)} / 100</p><p className="mt-2 text-sm text-stone-500">Model: {result.regression.model}</p><p className="mt-3 text-xs text-stone-500">{result.regression.interpretation}</p></CardContent></Card>
    </div>
    <h2 className="mt-10 text-2xl font-semibold">Closest historical shade records</h2>
    <div className="mt-4 grid gap-4 md:grid-cols-3">
      {result.recommendations.map((item)=><Card key={item.shade_code}><CardHeader><CardTitle>{item.shade_name}</CardTitle></CardHeader><CardContent className="space-y-2 text-sm">
        <p>Shade code: <strong>{item.shade_code}</strong></p><p>Category: {item.category}</p><p>Undertone: {item.undertone}</p><p>RGB distance: {item.rgb_distance}</p>
        {item.historical_match_confidence !== null && <p>Historical system score: {item.historical_match_confidence}</p>}
      </CardContent></Card>)}
    </div>
    <p className="mt-8 text-xs text-stone-500">These are similar historical records, not verified product matches. The regression output predicts the dataset's existing system score, not a calibrated probability. Lighting and RGB measurement differences can change results.</p>
  </main>;
}
