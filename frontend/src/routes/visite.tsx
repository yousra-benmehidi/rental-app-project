import { createFileRoute } from "@tanstack/react-router";
import { PageIntro } from "@/components/page-title";
import { VisiteForm } from "@/components/visite-form";

export const Route = createFileRoute("/visite")({
  validateSearch: (search): { bien?: number } => {
    const n = Number(search["bien"]);
    return Number.isInteger(n) && n > 0 ? { bien: n } : {};
  },
  component: Visite,
});

function Visite() {
  const { bien } = Route.useSearch();
  return (
    <div className="px-5 py-16 lg:px-10 lg:py-20">
      <div className="mx-auto max-w-3xl">
        <PageIntro title="Demander une visite">
          Indiquez vos coordonnées ainsi que la date et l'heure de visite souhaitées.
        </PageIntro>
        <div className="mt-12">
          <VisiteForm bien={bien} />
        </div>
      </div>
    </div>
  );
}
