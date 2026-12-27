import { z } from "zod";

const DATE_RE = /^(\d{2})\/(\d{2})\/(\d{4}) (\d{2}):(\d{2})$/;

/** Lit "JJ/MM/AAAA hh:mm". Renvoie null si ce n'est pas une vraie date de ce format. */
export function parseDateSouhaitee(value: string): Date | null {
  const m = DATE_RE.exec(value.trim());
  if (!m) return null;
  const [day, month, year, hour, minute] = m.slice(1).map(Number) as [
    number,
    number,
    number,
    number,
    number,
  ];
  if (hour > 23 || minute > 59) return null;
  const d = new Date(year, month - 1, day, hour, minute);
  if (d.getFullYear() !== year || d.getMonth() !== month - 1 || d.getDate() !== day) return null;
  return d;
}

export const visiteSchema = z.object({
  nom: z.string().trim().min(1, "Indiquez votre nom").max(100, "100 caractères maximum"),
  telephone: z
    .string()
    .trim()
    .min(1, "Indiquez votre téléphone")
    .max(30, "30 caractères maximum"),
  email: z
    .string()
    .trim()
    .min(1, "Indiquez votre e-mail")
    .max(255, "255 caractères maximum")
    .email("Adresse e-mail invalide"),
  date_souhaitee: z
    .string()
    .trim()
    .min(1, "Indiquez la date souhaitée")
    .refine((v) => parseDateSouhaitee(v) !== null, "Format attendu : JJ/MM/AAAA hh:mm")
    .refine((v) => {
      const d = parseDateSouhaitee(v);
      return d === null || d.getTime() > Date.now();
    }, "La date doit être dans le futur"),
  message: z.string().trim().max(1000, "1000 caractères maximum"),
  bien_id: z
    .number({ message: "Choisissez le bien concerné" })
    .int("Choisissez le bien concerné")
    .positive("Choisissez le bien concerné"),
});

export type VisiteInput = z.infer<typeof visiteSchema>;
