import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {
  title: "Cosmetic Shade Intelligence",
  description: "Tabular ML-based skin tone and cosmetic shade analysis"
};
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
