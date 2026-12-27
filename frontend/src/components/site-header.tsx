import { Link } from "@tanstack/react-router";
import { coordonnees } from "@/lib/coordonnees";

export function ChabniLogo({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 130 104" className={className} role="img" aria-label="CHABNI Promotion Immobilière">
      <g fill="none" stroke="currentColor" strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round">
        <path d="M44 62V22l9-8v48" />
        <path d="M53 18l9-6v50" />
        <path d="M62 26h9v36" />
        <path d="M80 62V44h-9" />
        <path d="M80 50h8v12" />
        <path d="M30 62h70" />
      </g>
      <text
        x="65"
        y="80"
        textAnchor="middle"
        className="fill-gold"
        style={{ fontFamily: "var(--font-sans)", fontSize: 12, letterSpacing: 3.5 }}
      >
        CHABNI
      </text>
      <text
        x="65"
        y="96"
        textAnchor="middle"
        fill="currentColor"
        style={{ fontFamily: "var(--font-sans)", fontSize: 5, letterSpacing: 2.2, fontWeight: 600 }}
      >
        PROMOTION IMMOBILIÈRE
      </text>
    </svg>
  );
}

const socials = [
  {
    name: "TikTok",
    url: coordonnees.tiktok,
    path: "M16.6 5.82a4.28 4.28 0 0 1-1.05-2.82h-3.1v12.4a2.59 2.59 0 1 1-2.59-2.6c.27 0 .53.04.77.12V9.76a5.74 5.74 0 1 0 4.92 5.68V9.01a7.35 7.35 0 0 0 4.3 1.38V7.3a4.28 4.28 0 0 1-3.25-1.48Z",
  },
  {
    name: "Facebook",
    url: coordonnees.facebook,
    path: "M13.5 21v-7.2h2.4l.4-3h-2.8V8.9c0-.87.25-1.46 1.5-1.46h1.5V4.76A20 20 0 0 0 14.3 4.6c-2.2 0-3.7 1.34-3.7 3.8v2.4H8.2v3h2.4V21h2.9Z",
  },
  {
    name: "Instagram",
    url: coordonnees.instagram,
    path: "M12 7.4a4.6 4.6 0 1 0 0 9.2 4.6 4.6 0 0 0 0-9.2Zm0 7.6a3 3 0 1 1 0-6 3 3 0 0 1 0 6Zm5.85-7.78a1.07 1.07 0 1 1-2.14 0 1.07 1.07 0 0 1 2.14 0ZM16.4 3H7.6A4.6 4.6 0 0 0 3 7.6v8.8A4.6 4.6 0 0 0 7.6 21h8.8a4.6 4.6 0 0 0 4.6-4.6V7.6A4.6 4.6 0 0 0 16.4 3Zm3 13.4a3 3 0 0 1-3 3H7.6a3 3 0 0 1-3-3V7.6a3 3 0 0 1 3-3h8.8a3 3 0 0 1 3 3v8.8Z",
  },
];

export function SocialIcons() {
  return (
    <ul className="flex items-center gap-3">
      {socials.map((s) => {
        const circle =
          "flex size-11 items-center justify-center rounded-full border border-gold/60 text-gold lg:size-14";
        const icon = (
          <svg viewBox="0 0 24 24" className="size-5 lg:size-6" fill="currentColor" aria-hidden="true">
            <path d={s.path} />
          </svg>
        );
        return (
          <li key={s.name}>
            {s.url ? (
              <a
                href={s.url}
                target="_blank"
                rel="noreferrer"
                aria-label={s.name}
                className={`${circle} transition-colors hover:bg-gold hover:text-gold-foreground`}
              >
                {icon}
              </a>
            ) : (
              <span role="img" aria-label={s.name} title={`${s.name} — lien à venir`} className={circle}>
                {icon}
              </span>
            )}
          </li>
        );
      })}
    </ul>
  );
}

const navClass =
  "border-b border-transparent pb-1 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground transition-colors hover:text-gold sm:text-sm lg:text-base";
const activeProps = { className: "border-gold! text-gold!" };

export function SiteHeader() {
  return (
    <header className="bg-navy text-navy-foreground">
      <div className="mx-auto grid max-w-[1800px] grid-cols-[auto_1fr] items-center gap-x-6 gap-y-3 px-5 py-3 lg:grid-cols-[1fr_auto_1fr] lg:px-12">
        <Link to="/" aria-label="CHABNI — Accueil" className="justify-self-start">
          <ChabniLogo className="h-20 w-auto lg:h-24" />
        </Link>
        <div className="justify-self-end lg:order-3">
          <SocialIcons />
        </div>
        <nav
          aria-label="Navigation principale"
          className="col-span-2 flex items-center justify-center gap-6 pb-2 sm:gap-10 lg:order-2 lg:col-span-1 lg:gap-12 lg:pb-0"
        >
          <Link to="/" className={navClass} activeProps={activeProps} activeOptions={{ exact: true }}>
            Accueil
          </Link>
          <Link to="/biens" className={navClass} activeProps={activeProps}>
            Nos biens
          </Link>
          <Link to="/contacts" className={navClass} activeProps={activeProps}>
            Contacts
          </Link>
        </nav>
      </div>
    </header>
  );
}
