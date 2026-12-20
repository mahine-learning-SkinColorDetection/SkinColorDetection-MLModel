import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
export default function Home() {
  return <main className="mx-auto max-w-5xl px-6 py-16">
    <p className="text-sm font-semibold uppercase tracking-widest text-rose-700">Cosmetic Shade Intelligence</p>
    <h1 className="mt-4 max-w-3xl text-4xl font-bold tracking-tight md:text-6xl">Find a closer cosmetic shade match using your skin color.</h1>
    <p className="mt-5 max-w-2xl text-lg text-stone-600">Enter RGB values to see a predicted skin-tone category, an estimated historical matching-system confidence score and similar shade records.</p>
    <div className="mt-8"><Button asChild><Link href="/analyze">Start shade analysis</Link></Button></div>
    <div className="mt-12 grid gap-4 md:grid-cols-3">
      {["Skin-tone classification","Match-confidence regression","Similar shade lookup"].map((item)=><Card key={item}><CardHeader><CardTitle>{item}</CardTitle></CardHeader><CardContent className="text-sm text-stone-600">A separate step in the tabular machine-learning workflow.</CardContent></Card>)}
    </div>
    <p className="mt-8 text-xs text-stone-500">Prototype only. RGB values can vary with lighting, camera processing and display calibration. Validate shades before purchase.</p>
  </main>;
}
