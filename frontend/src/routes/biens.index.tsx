import { useState, type FormEvent } from "react";
import { createFileRoute, Link } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { PageIntro } from "@/components/page-title";
import { Input } from "@/components/ui/input";
import { listBiens, type Filtres } from "@/lib/api";

export const Route = createFileRoute("/biens/")({
  component: Biens,
});

export function StatutBadge({ statut }: { statut: string }) {
  const style =
    statut === "disponible" ? "border-gold text-gold" : "border-muted-foreground text-muted-foreground";
  return (
    <span className={`border px-2 py-0.5 text-[0.65rem] font-medium uppercase tracking-[0.18em] ${style}`}>
      {statut}
    </span>
  );
}

function Biens() {
  const [filtres, setFiltres] = useState<Filtres>({ statut: "disponible" });
  const biens = useQuery({
    queryKey: ["biens", filtres],
    queryFn: () => listBiens(filtres),
  });

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    const read = (k: string) => String(form.get(k) ?? "").trim();
    setFiltres({
      transaction: read("transaction"),
      ville: read("ville"),
      prix_max: read("prix_max"),
      statut: form.get("disponibles") ? "disponible" : "",
    });
  }

  return (
    <div className="px-5 py-16 lg:px-10 lg:py-20">
      <div className="mx-auto max-w-6xl">
        <PageIntro title="Nos biens">
          Appartements, maisons, studios et terrains, à vendre ou à louer.
        </PageIntro>

        <form
          onSubmit={onSubmit}
          className="mt-12 grid items-end gap-4 border border-border bg-card p-6 sm:grid-cols-2 lg:grid-cols-[1fr_1fr_1fr_auto_auto]"
        >
          <label className="grid gap-2 text-xs font-medium uppercase tracking-[0.18em]">
            Transaction
            <select
              name="transaction"
              className="h-9 rounded-md border border-input bg-card px-3 text-sm normal-case tracking-normal"
            >
              <option value="">Vente et location</option>
              <option value="vente">Vente</option>
              <option value="location">Location</option>
            </select>
          </label>
          <label className="grid gap-2 text-xs font-medium uppercase tracking-[0.18em]">
            Ville
            <Input name="ville" placeholder="Paris" className="bg-card normal-case tracking-normal" />
          </label>
          <label className="grid gap-2 text-xs font-medium uppercase tracking-[0.18em]">
            Prix maximum (€)
            <Input
              name="prix_max"
              type="number"
              min={0}
              className="bg-card normal-case tracking-normal"
            />
          </label>
          <label className="flex items-center gap-2 pb-2 text-xs font-medium uppercase tracking-[0.18em]">
            <input type="checkbox" name="disponibles" defaultChecked />
            Disponibles
          </label>
          <button
            type="submit"
            className="bg-navy px-6 py-2.5 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground transition-colors hover:bg-gold"
          >
            Filtrer
          </button>
        </form>

        <div className="mt-10">
          {biens.isLoading && <p>Chargement des biens…</p>}
          {biens.isError && (
            <p role="alert" className="text-destructive">
              La liste des biens est momentanément indisponible.
            </p>
          )}
          {biens.data && biens.data.length === 0 && <p>Aucun bien ne correspond à votre recherche.</p>}
          <ul className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
            {biens.data?.map((b) => (
              <li key={b.id} className="flex flex-col border border-border bg-card p-6">
                <div className="flex items-start justify-between gap-3">
                  <p className="text-xs font-medium uppercase tracking-[0.18em] text-muted-foreground">
                    {b.transaction} · {b.type}
                  </p>
                  <StatutBadge statut={b.statut} />
                </div>
                <h2 className="mt-3 font-display text-2xl font-bold text-gold">{b.titre}</h2>
                <p className="mt-1 text-sm text-muted-foreground">
                  {b.ville} · {b.surface} m²
                </p>
                <p className="mt-4 font-display text-2xl font-bold">{b.prix_label}</p>
                <div className="mt-auto pt-6">
                  <Link
                    to="/biens/$id"
                    params={{ id: String(b.id) }}
                    className="border border-gold px-5 py-2.5 text-xs font-medium uppercase tracking-[0.18em] text-gold transition-colors hover:bg-gold hover:text-gold-foreground"
                  >
                    Voir le bien
                  </Link>
                </div>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
