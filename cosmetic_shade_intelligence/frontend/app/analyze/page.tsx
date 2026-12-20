'use client';
import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
export default function AnalyzePage() {
  const router = useRouter();
  const [rgb,setRgb] = useState({red:180,green:135,blue:110});
  const [error,setError] = useState("");
  const [loading,setLoading] = useState(false);
  const hex = `#${[rgb.red,rgb.green,rgb.blue].map(v=>v.toString(16).padStart(2,"0")).join("")}`;
  function update(key: keyof typeof rgb, value: string) {
    const n = Number(value);
    setRgb(old=>({...old,[key]: Number.isFinite(n) ? Math.max(0,Math.min(255,Math.round(n))) : 0}));
  }
  function submit(e: React.SubmitEvent<HTMLFormElement>) {
    e.preventDefault(); setError(""); setLoading(true);
    try {
      sessionStorage.setItem("shade-rgb", JSON.stringify(rgb));
      router.push(`/results?red=${rgb.red}&green=${rgb.green}&blue=${rgb.blue}`);
    } catch { setError("Could not continue. Please try again."); }
    finally { setLoading(false); }
  }
  return <main className="mx-auto max-w-3xl px-6 py-12">
    <h1 className="text-3xl font-bold">Enter your RGB skin color</h1>
    <p className="mt-2 text-stone-600">Enter measured RGB values or use the color picker. Use consistent lighting and a calibrated source where possible.</p>
    <Card className="mt-8"><CardHeader><CardTitle>Skin color input</CardTitle></CardHeader><CardContent>
      <form onSubmit={submit} className="space-y-5">
        {(["red","green","blue"] as const).map((key)=><label key={key} className="block">
          <span className="mb-1 block text-sm font-medium capitalize">{key} (0-255)</span>
          <input className="w-full rounded-md border border-stone-300 bg-white p-3" type="number" min="0" max="255" value={rgb[key]} onChange={e=>update(key,e.target.value)} required />
        </label>)}
        <label className="block"><span className="mb-1 block text-sm font-medium">Color picker</span>
          <input aria-label="Select RGB color" className="h-12 w-full" type="color" value={hex} onChange={e=>{const v=e.target.value;setRgb({red:Number.parseInt(v.slice(1,3),16),green:Number.parseInt(v.slice(3,5),16),blue:Number.parseInt(v.slice(5,7),16)});}} />
        </label>
        <div className="flex items-center gap-3 rounded-lg border p-3"><div className="h-12 w-12 rounded-md border" style={{backgroundColor:hex}}/><div><p className="text-sm font-medium">Selected color</p><p className="text-sm text-stone-600">{hex} · RGB({rgb.red}, {rgb.green}, {rgb.blue})</p></div></div>
        {error && <p role="alert" className="text-sm text-red-700">{error}</p>}
        <Button type="submit" disabled={loading}>{loading ? "Preparing..." : "Analyze skin color"}</Button>
      </form>
    </CardContent></Card>
  </main>;
}
