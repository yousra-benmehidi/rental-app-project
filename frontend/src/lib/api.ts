// Appels vers les microservices. En production, le navigateur parle à une seule adresse :
// la passerelle Istio, qui envoie /api/biens vers Biens et /api/visites vers Visites.
const API = "/api";

export type Bien = {
  id: number;
  titre: string;
  type: string;
  transaction: "vente" | "location";
  ville: string;
  surface: number | string;
  prix: number | string;
  prix_label: string;
  statut: "disponible" | "vendu" | "loue";
  description: string;
  vendeur_nom: string;
  vendeur_email: string;
  created_at: string;
};

export type Filtres = {
  transaction?: string;
  ville?: string;
  prix_max?: string;
  statut?: string;
};

export type VisiteEnvoyee = {
  bien_id: number;
  nom: string;
  telephone: string;
  email: string;
  date_souhaitee: string; // "JJ/MM/AAAA hh:mm"
  message: string;
};

/** Erreur renvoyée par un service : code HTTP + corps JSON (ex. 404, 409, 503). */
export class ApiError extends Error {
  status: number;
  body: unknown;
  constructor(status: number, body: unknown) {
    super(`HTTP ${status}`);
    this.status = status;
    this.body = body;
  }
}

async function lire(res: Response) {
  const body = await res.json().catch(() => null);
  if (!res.ok) throw new ApiError(res.status, body);
  return body;
}

export async function listBiens(filtres: Filtres = {}): Promise<Bien[]> {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(filtres)) if (v) qs.set(k, v);
  const data = await lire(await fetch(`${API}/biens?${qs.toString()}`));
  // Liste simple ou liste paginée {count, results}
  return Array.isArray(data) ? data : (data?.results ?? []);
}

export async function getBien(id: number): Promise<Bien> {
  return lire(await fetch(`${API}/biens/${id}`));
}

export async function createVisite(visite: VisiteEnvoyee): Promise<{ id: number; statut: string }> {
  return lire(
    await fetch(`${API}/visites`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(visite),
    }),
  );
}
