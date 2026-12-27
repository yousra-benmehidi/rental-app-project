import { useState, type FormEvent, type ReactNode } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { ApiError, createVisite, listBiens } from "@/lib/api";
import { visiteSchema } from "@/lib/visite-schema";

type FieldName = "nom" | "telephone" | "email" | "date_souhaitee" | "message" | "bien_id";
type Errors = Partial<Record<FieldName, string>>;
const fieldNames: readonly string[] = [
  "nom",
  "telephone",
  "email",
  "date_souhaitee",
  "message",
  "bien_id",
];
const isFieldName = (k: unknown): k is FieldName => typeof k === "string" && fieldNames.includes(k);

/** Traduit une erreur renvoyée par le service Visites en message lisible. */
function messageErreur(error: unknown): { general: string; champs: Errors } {
  if (error instanceof ApiError) {
    if (error.status === 404) return { general: "Ce bien n'existe pas.", champs: {} };
    if (error.status === 409) return { general: "Ce bien n'est plus disponible.", champs: {} };
    if (error.status === 503)
      return {
        general: "Le service est momentanément indisponible. Merci de réessayer dans un instant.",
        champs: {},
      };
    if (error.status === 400 && error.body && typeof error.body === "object") {
      const champs: Errors = {};
      for (const [k, v] of Object.entries(error.body as Record<string, unknown>)) {
        if (isFieldName(k)) champs[k] = Array.isArray(v) ? String(v[0]) : String(v);
      }
      return { general: "Merci de vérifier les champs du formulaire.", champs };
    }
  }
  return { general: "Votre demande n'a pas pu être envoyée. Merci de réessayer.", champs: {} };
}

/** Formulaire de demande de visite, partagé par /visite et /contacts. */
export function VisiteForm({ bien }: { bien?: number | undefined }) {
  const [errors, setErrors] = useState<Errors>({});
  const [general, setGeneral] = useState<string | null>(null);

  // Seuls les biens disponibles peuvent être visités.
  const biens = useQuery({
    queryKey: ["biens", "disponibles"],
    queryFn: () => listBiens({ statut: "disponible" }),
  });

  const mutation = useMutation({
    mutationFn: createVisite,
    onError: (error) => {
      const { general: g, champs } = messageErreur(error);
      setGeneral(g);
      setErrors(champs);
    },
  });

  function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (mutation.isPending) return;
    const form = new FormData(event.currentTarget);
    const read = (key: string) => {
      const v = form.get(key);
      return typeof v === "string" ? v : "";
    };
    const parsed = visiteSchema.safeParse({
      nom: read("nom"),
      telephone: read("telephone"),
      email: read("email"),
      date_souhaitee: read("date_souhaitee"),
      message: read("message"),
      bien_id: Number(read("bien_id")),
    });
    if (!parsed.success) {
      const next: Errors = {};
      for (const issue of parsed.error.issues) {
        const key = issue.path[0];
        if (isFieldName(key)) next[key] ??= issue.message;
      }
      setErrors(next);
      setGeneral(null);
      return;
    }
    setErrors({});
    setGeneral(null);
    // Champ piège : un humain le laisse vide. Un robot le remplit : on fait semblant d'envoyer.
    if (read("site_web")) return;
    mutation.mutate(parsed.data);
  }

  if (mutation.isSuccess) {
    const echec = mutation.data?.statut === "echec";
    return (
      <div role="status" className="border border-gold bg-card p-8">
        <p className="font-display text-2xl font-bold text-gold">
          Merci, votre demande de visite a bien été enregistrée.
        </p>
        {echec && (
          <p className="mt-3 text-sm text-muted-foreground">
            La notification au vendeur n'a pas pu partir pour l'instant, mais votre demande est
            conservée.
          </p>
        )}
        <button
          type="button"
          onClick={() => mutation.reset()}
          className="mt-6 border border-gold px-6 py-3 text-xs font-medium uppercase tracking-[0.18em] text-gold transition-colors hover:bg-gold hover:text-gold-foreground"
        >
          Faire une autre demande
        </button>
      </div>
    );
  }

  const options = biens.data ?? [];
  const preselected = bien !== undefined && options.some((b) => b.id === bien) ? bien : undefined;

  return (
    <form onSubmit={onSubmit} noValidate className="grid gap-6 sm:grid-cols-2">
      <div className="sm:col-span-2">
        <Field id="bien_id" label="Bien concerné" error={errors.bien_id}>
          <select
            id="bien_id"
            name="bien_id"
            // `key` : le choix est recalculé une fois la liste chargée
            key={`${options.length}-${preselected ?? ""}`}
            defaultValue={preselected ?? ""}
            className="h-9 w-full rounded-md border border-input bg-card px-3 text-base focus-visible:outline-hidden focus-visible:ring-1 focus-visible:ring-ring md:text-sm"
          >
            <option value="">
              {biens.isLoading ? "Chargement des biens…" : "Choisissez un bien"}
            </option>
            {options.map((b) => (
              <option key={b.id} value={b.id}>
                N° {b.id} — {b.titre} ({b.ville}, {b.prix_label})
              </option>
            ))}
          </select>
        </Field>
        {biens.isError && (
          <p role="alert" className="mt-2 text-sm text-destructive">
            La liste des biens est momentanément indisponible.
          </p>
        )}
      </div>
      <Field id="nom" label="Nom" error={errors.nom}>
        <Input id="nom" name="nom" autoComplete="name" maxLength={100} className="bg-card" />
      </Field>
      <Field id="telephone" label="Téléphone" error={errors.telephone}>
        <Input
          id="telephone"
          name="telephone"
          type="tel"
          autoComplete="tel"
          maxLength={30}
          className="bg-card"
        />
      </Field>
      <Field id="email" label="E-mail" error={errors.email}>
        <Input
          id="email"
          name="email"
          type="email"
          autoComplete="email"
          maxLength={255}
          className="bg-card"
        />
      </Field>
      <Field
        id="date_souhaitee"
        label="Date et heure souhaitées"
        error={errors.date_souhaitee}
        hint="Format JJ/MM/AAAA hh:mm, par exemple 20/01/2027 15:30"
      >
        <Input
          id="date_souhaitee"
          name="date_souhaitee"
          inputMode="numeric"
          placeholder="JJ/MM/AAAA hh:mm"
          maxLength={16}
          aria-describedby="date_souhaitee-hint"
          className="bg-card"
        />
      </Field>
      <div className="sm:col-span-2">
        <Field id="message" label="Message pour le vendeur (facultatif)" error={errors.message}>
          <Textarea id="message" name="message" rows={5} maxLength={1000} className="bg-card" />
        </Field>
      </div>
      <div className="hidden" aria-hidden="true">
        <label htmlFor="site_web">Site web</label>
        <input id="site_web" name="site_web" tabIndex={-1} autoComplete="off" />
      </div>
      <div className="sm:col-span-2">
        <button
          type="submit"
          disabled={mutation.isPending}
          className="bg-navy px-8 py-3.5 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground transition-colors hover:bg-gold disabled:opacity-60"
        >
          {mutation.isPending ? "Envoi en cours…" : "Envoyer la demande"}
        </button>
        {general && (
          <p role="alert" className="mt-4 text-sm text-destructive">
            {general}
          </p>
        )}
      </div>
    </form>
  );
}

function Field({
  id,
  label,
  error,
  hint,
  children,
}: {
  id: string;
  label: string;
  error: string | undefined;
  hint?: string;
  children: ReactNode;
}) {
  return (
    <div className="grid content-start gap-2">
      <Label htmlFor={id} className="text-xs font-medium uppercase tracking-[0.18em]">
        {label}
      </Label>
      {children}
      {hint && (
        <p id={`${id}-hint`} className="text-xs text-muted-foreground">
          {hint}
        </p>
      )}
      {error && (
        <p role="alert" className="text-sm text-destructive">
          {error}
        </p>
      )}
    </div>
  );
}
