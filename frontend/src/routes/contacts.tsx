import { createFileRoute } from "@tanstack/react-router";
import { AtSign, Mail, MessageCircle, Music2 } from "lucide-react";
import { coordonnees as infos } from "@/lib/coordonnees";
import { PageIntro } from "@/components/page-title";
import { VisiteForm } from "@/components/visite-form";

export const Route = createFileRoute("/contacts")({
  component: Contacts,
});

const handle = (v: string) => v.replace(/^https?:\/\/[^/]+\//, "").replace(/\/$/, "");
const coordonnees = [
  {
    icon: Mail,
    label: "E-mail",
    value: infos.email,
    href: infos.email ? `mailto:${infos.email}` : null,
  },
  {
    icon: MessageCircle,
    label: "WhatsApp",
    value: infos.whatsapp ? `+${infos.whatsapp}` : null,
    href: infos.whatsapp ? `https://wa.me/${infos.whatsapp}` : null,
  },
  {
    icon: AtSign,
    label: "Instagram",
    value: infos.instagram ? handle(infos.instagram) : null,
    href: infos.instagram,
  },
  {
    icon: Music2,
    label: "TikTok",
    value: infos.tiktok ? handle(infos.tiktok) : null,
    href: infos.tiktok,
  },
];

function Contacts() {
  return (
    <div className="px-5 py-16 lg:px-10 lg:py-20">
      <div className="mx-auto max-w-6xl">
        <PageIntro title="Contactez-nous">
          Une question sur nos résidences ou un projet immobilier ? Demandez une visite ou
          écrivez-nous directement, notre équipe vous répondra.
        </PageIntro>

        <div className="mt-16 grid gap-12 lg:grid-cols-[2fr_3fr]">
          <section
            aria-labelledby="coordonnees"
            className="bg-navy p-8 text-navy-foreground lg:p-10"
          >
            <h2 id="coordonnees" className="font-display text-3xl font-bold text-gold">
              Nos coordonnées
            </h2>
            <ul className="mt-8 space-y-7">
              {coordonnees.map(({ icon: Icon, label, value, href }) => (
                <li key={label} className="grid grid-cols-[auto_minmax(0,1fr)] gap-4">
                  <span className="flex size-11 items-center justify-center rounded-full border border-gold/60 text-gold">
                    <Icon className="size-5" aria-hidden="true" />
                  </span>
                  <div>
                    <p className="text-xs font-medium uppercase tracking-[0.18em] text-gold">
                      {label}
                    </p>
                    {value && href ? (
                      <a
                        href={href}
                        target="_blank"
                        rel="noreferrer"
                        className="mt-1 block break-words hover:text-gold"
                      >
                        {value}
                      </a>
                    ) : (
                      <p className="mt-1 italic opacity-80">À compléter</p>
                    )}
                  </div>
                </li>
              ))}
            </ul>
          </section>

          <section aria-labelledby="formulaire">
            <h2 id="formulaire" className="font-display text-3xl font-bold text-gold">
              Demander une visite
            </h2>
            <div className="mt-8">
              <VisiteForm />
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
