import { createFileRoute, Link } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { GoldRule } from "@/components/page-title";
import { ApiError, getBien } from "@/lib/api";
import { StatutBadge } from "./biens.index";

export const Route = createFileRoute("/biens/$id")({
  component: BienDetail,
});

function BienDetail() {
  const { id } = Route.useParams();
  const bien = useQuery({
    queryKey: ["bien", id],
    queryFn: () => getBien(Number(id)),
    retry: false,
  });

  if (bien.isLoading) return <p className="px-5 py-16 lg:px-10">Chargement…</p>;
  if (bien.isError || !bien.data) {
    const introuvable = bien.error instanceof ApiError && bien.error.status === 404;
    return (
      <div className="px-5 py-16 lg:px-10">
        <p role="alert" className="text-destructive">
          {introuvable ? "Ce bien n'existe pas." : "Ce bien est momentanément indisponible."}
        </p>
        <Link to="/biens" className="mt-6 inline-block text-gold underline">
          Retour aux biens
        </Link>
      </div>
    );
  }

  const b = bien.data;
  const lignes: [string, string][] = [
    ["Transaction", b.transaction],
    ["Type", b.type],
    ["Ville", b.ville],
    ["Surface", `${b.surface} m²`],
    ["Prix", b.prix_label],
  ];

  return (
    <div className="px-5 py-16 lg:px-10 lg:py-20">
      <div className="mx-auto max-w-4xl">
        <Link to="/biens" className="text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground hover:text-gold">
          ← Tous les biens
        </Link>
        <div className="mt-6 flex flex-wrap items-center gap-4">
          <h1 className="font-display text-4xl font-bold text-gold sm:text-5xl">{b.titre}</h1>
          <StatutBadge statut={b.statut} />
        </div>
        <GoldRule className="mt-7" />

        <dl className="mt-10 grid gap-6 border border-border bg-card p-8 sm:grid-cols-2">
          {lignes.map(([label, value]) => (
            <div key={label}>
              <dt className="text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground">
                {label}
              </dt>
              <dd className="mt-1 text-lg capitalize">{value}</dd>
            </div>
          ))}
        </dl>

        {b.description && <p className="mt-8 text-lg leading-loose">{b.description}</p>}

        <div className="mt-10">
          {b.statut === "disponible" ? (
            <Link
              to="/visite"
              search={{ bien: b.id }}
              className="bg-navy px-8 py-3.5 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground transition-colors hover:bg-gold"
            >
              Demander une visite
            </Link>
          ) : (
            <p className="text-muted-foreground">
              Ce bien n'est plus disponible : aucune visite ne peut être demandée.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
