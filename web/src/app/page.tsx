import { BiteMindApp } from "@/components/BiteMindApp";
import { Footer } from "@/components/Footer";
import { Header } from "@/components/Header";
import { Notice } from "@/components/ui";
import { loadBootstrap } from "@/lib/server-api";

// Catalog status must be read at request time, not baked in at build time.
export const dynamic = "force-dynamic";

export default async function Page() {
  const boot = await loadBootstrap();

  return (
    <div className="min-h-screen">
      <div className="mx-auto max-w-[1360px] px-4 py-4 md:px-8 md:py-6">
        <Header status={boot.ok ? boot.status : null} />

        <main className="mt-6">
          {boot.ok ? (
            <BiteMindApp options={boot.options} llmConfigured={boot.status.llm_configured} />
          ) : (
            <Notice tone="error" title="Restaurant data unavailable">
              {boot.message}
            </Notice>
          )}
        </main>

        <Footer />
      </div>
    </div>
  );
}
