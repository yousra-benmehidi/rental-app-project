import { Link } from "@tanstack/react-router";

export function SiteFooter() {
  return (
    <footer className="bg-navy text-navy-foreground">
      <div className="mx-auto flex max-w-[1800px] flex-col items-center justify-between gap-4 px-5 py-8 text-sm sm:flex-row lg:px-12">
        <p className="tracking-wide">CHABNI Promotion Immobilière</p>
        <nav aria-label="Pied de page" className="flex gap-6 text-xs uppercase tracking-[0.18em]">
          <Link to="/biens" className="hover:text-gold">
            Nos biens
          </Link>
          <Link to="/contacts" className="hover:text-gold">
            Contacts
          </Link>
        </nav>
      </div>
    </footer>
  );
}
