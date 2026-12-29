import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Link, Outlet, createRootRoute } from "@tanstack/react-router";
import { SiteHeader } from "../components/site-header";
import { SiteFooter } from "../components/site-footer";

// Un seul client de requêtes pour toute l'application (cache des appels à l'API).
const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

function NotFound() {
  return (
    <div className="px-5 py-24 text-center">
      <h1 className="font-display text-6xl font-bold text-gold">404</h1>
      <p className="mt-4 text-lg">Cette page n'existe pas.</p>
      <Link
        to="/"
        className="mt-8 inline-block bg-navy px-6 py-3 text-xs font-medium uppercase tracking-[0.18em] text-navy-foreground hover:bg-gold"
      >
        Retour à l'accueil
      </Link>
    </div>
  );
}

export const Route = createRootRoute({
  component: RootComponent,
  notFoundComponent: NotFound,
});

function RootComponent() {
  return (
    <QueryClientProvider client={queryClient}>
      <div className="flex min-h-screen flex-col">
        <SiteHeader />
        <main className="flex-1">
          <Outlet />
        </main>
        <SiteFooter />
      </div>
    </QueryClientProvider>
  );
}
