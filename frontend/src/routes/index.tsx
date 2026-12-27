import { createFileRoute, Link } from "@tanstack/react-router";
import { GoldRule } from "@/components/page-title";

export const Route = createFileRoute("/")({
  component: Index,
});

function Index() {
  return (
    <>
      <section className="relative isolate flex flex-col lg:min-h-[min(calc(100vh-7.5rem),48rem)] lg:flex-row lg:items-center">
        <div className="relative z-10 px-5 py-16 lg:w-1/2 lg:px-10 lg:py-24">
          <h1 className="font-display text-4xl font-bold text-gold sm:text-5xl">
            Promotion immobilière CHABNI
          </h1>
          <GoldRule className="mt-7" />
          <p className="mt-8 max-w-3xl text-lg leading-loose">
            CHABNI Promotion Immobilière conçoit et réalise des appartements haut de gamme, où
            l'architecture moderne rencontre une qualité de construction irréprochable. Votre
            partenaire de confiance pour tous vos projets immobiliers, à l'achat comme à la
            location.
          </p>
          <div className="mt-10 flex flex-wrap gap-4">
            <Link
              to="/biens"
              className="bg-navy px-6 py-3 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground transition-colors hover:bg-gold"
            >
              Voir nos biens
            </Link>
            <Link
              to="/visite"
              className="border border-gold px-6 py-3 text-xs font-medium uppercase tracking-[0.18em] text-gold transition-colors hover:bg-gold hover:text-gold-foreground"
            >
              Demander une visite
            </Link>
          </div>
        </div>
        <div className="relative h-96 lg:absolute lg:inset-y-0 lg:right-0 lg:-z-10 lg:h-auto lg:w-[58%]">
          <img
            src="/images/hero.jpg"
            alt="Résidence CHABNI aux façades claires et balcons vitrés"
            fetchPriority="high"
            className="size-full object-cover object-top"
          />
          <div
            aria-hidden="true"
            className="absolute inset-0 hidden bg-linear-to-r from-background via-background/40 via-25% to-transparent to-50% lg:block"
          />
        </div>
      </section>

      <section className="border-t border-border px-5 py-20 lg:px-10">
        <div className="mx-auto grid max-w-6xl items-center gap-10 md:grid-cols-2">
          <img
            src="/images/nuit.jpg"
            alt="Résidence CHABNI illuminée à la tombée de la nuit"
            loading="lazy"
            className="aspect-4/3 w-full object-cover"
          />
          <div>
            <p className="text-xs font-medium uppercase tracking-[0.2em] text-muted-foreground">
              Vente et location
            </p>
            <h2 className="mt-3 font-display text-4xl font-bold text-gold">Trouvez votre bien</h2>
            <GoldRule className="mt-5" />
            <p className="mt-6 leading-loose">
              Filtrez nos biens par type de transaction, ville et prix, consultez la fiche détaillée
              et demandez une visite en quelques clics : le vendeur est prévenu automatiquement.
            </p>
            <div className="mt-8">
              <Link
                to="/biens"
                className="bg-navy px-6 py-3 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground transition-colors hover:bg-gold"
              >
                Parcourir les biens
              </Link>
            </div>
          </div>
        </div>
      </section>
    </>
  );
}
