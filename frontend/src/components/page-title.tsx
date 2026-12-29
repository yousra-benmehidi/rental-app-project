import type { ReactNode } from "react";

export function GoldRule({ className = "" }: { className?: string }) {
  return <span aria-hidden="true" className={`block h-px w-28 bg-linear-to-r from-gold to-transparent ${className}`} />;
}

export function PageIntro({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="max-w-3xl">
      <h1 className="font-display text-4xl font-bold text-gold sm:text-5xl">{title}</h1>
      <GoldRule className="mt-7" />
      <p className="mt-8 text-lg leading-loose">{children}</p>
    </div>
  );
}
