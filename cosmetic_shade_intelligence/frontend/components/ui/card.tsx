import * as React from "react";
import { cn } from "@/lib/utils";
export function Card({ className, ...props }: Readonly<React.HTMLAttributes<HTMLDivElement>>) {
  return <div className={cn("rounded-xl border border-stone-200 bg-white shadow-sm", className)} {...props} />;
}

export function CardHeader({ className, ...props }: Readonly<React.HTMLAttributes<HTMLDivElement>>) {
  return <div className={cn("p-5 pb-2", className)} {...props} />;
}

type CardTitleProps = Readonly<React.HTMLAttributes<HTMLHeadingElement> & { children: React.ReactNode }>;

export function CardTitle({ className, children, ...props }: CardTitleProps) {
  return <h2 className={cn("font-semibold text-lg", className)} {...props}>{children}</h2>;
}

export function CardContent({ className, ...props }: Readonly<React.HTMLAttributes<HTMLDivElement>>) {
  return <div className={cn("p-5 pt-2", className)} {...props} />;
}
