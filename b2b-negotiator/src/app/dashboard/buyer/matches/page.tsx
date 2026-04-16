"use client";

import { useEffect, useState } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import { Card, Badge, Button, Stack, Grid, Spinner, Alert, PageHeader, Tooltip } from "@/ui-kit";
import api from "@/lib/api";

interface Match {
  rank: number;
  service_id: string;
  title: string;
  category: string;
  base_price: number;
  pricing_model: string;
  regions: string[];
  certifications: string[];
  seller: { id: string; company_name: string; name: string } | null;
  scores: {
    composite: number;
    price_fit: number;
    category_match: number;
    region_match: number;
    certification_match: number;
  };
  match_percentage: number;
}

export default function MatchesPage() {
  const params = useSearchParams();
  const router = useRouter();
  const reqId = params.get("req") ?? "";
  const [matches, setMatches] = useState<Match[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!reqId) {
      setError("No requirement ID provided");
      setLoading(false);
      return;
    }
    api.get(`/matching/${reqId}`)
      .then((r) => setMatches(r.data.matches))
      .catch(() => setError("Failed to load matches"))
      .finally(() => setLoading(false));
  }, [reqId]);

  if (loading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Spinner size="lg" />
      </div>
    );
  }

  return (
    <div className="fade-in">
      <PageHeader
        title="Match Results"
        subtitle={`${matches.length} vendor services matched your requirement`}
        actions={
          <Button variant="secondary" onClick={() => router.push("/dashboard/buyer")}>
            Back to Dashboard
          </Button>
        }
      />

      {error && <Alert variant="error" title={error} className="mt-4" />}

      {matches.length === 0 && !error ? (
        <Card className="mt-6">
          <Stack gap="2" align="center" className="py-12">
            <p className="body-sm">No matches found for this requirement.</p>
            <Button variant="secondary" onClick={() => router.push("/dashboard/buyer/new-requirement")}>
              Try a different requirement
            </Button>
          </Stack>
        </Card>
      ) : (
        <Stack gap="3" className="mt-6 stagger-in">
          {matches.map((m) => (
            <Card key={m.service_id} className="relative overflow-visible">
              {/* Match percentage badge */}
              <div className="absolute -top-2 -right-2 z-10">
                <div className="bg-[var(--color-primary)] text-[var(--color-button-text)] rounded-full px-3 py-1 body-sm font-bold shadow-[var(--shadow-md)]">
                  {m.match_percentage}%
                </div>
              </div>

              <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                {/* Left: service info */}
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="caption">#{m.rank}</span>
                    <h3 className="heading-lg text-[var(--color-text)]">{m.title}</h3>
                  </div>

                  <p className="body-sm text-[var(--color-text-muted)] mb-3">
                    {m.seller?.company_name ?? "Unknown vendor"} · {m.category}
                  </p>

                  <div className="flex flex-wrap gap-2 mb-3">
                    {m.certifications.map((cert) => (
                      <Badge key={cert} variant="info">{cert}</Badge>
                    ))}
                    {m.regions.map((region) => (
                      <Badge key={region} variant="default">{region}</Badge>
                    ))}
                  </div>

                  {/* Score breakdown */}
                  <div className="flex flex-wrap gap-4">
                    <Tooltip content={`Price fit: ${(m.scores.price_fit * 100).toFixed(0)}%`}>
                      <ScoreBar label="Price" value={m.scores.price_fit} />
                    </Tooltip>
                    <Tooltip content={`Category: ${(m.scores.category_match * 100).toFixed(0)}%`}>
                      <ScoreBar label="Category" value={m.scores.category_match} />
                    </Tooltip>
                    <Tooltip content={`Region: ${(m.scores.region_match * 100).toFixed(0)}%`}>
                      <ScoreBar label="Region" value={m.scores.region_match} />
                    </Tooltip>
                    <Tooltip content={`Certs: ${(m.scores.certification_match * 100).toFixed(0)}%`}>
                      <ScoreBar label="Certs" value={m.scores.certification_match} />
                    </Tooltip>
                  </div>
                </div>

                {/* Right: price + action */}
                <div className="flex flex-col items-end gap-2 shrink-0">
                  <p className="heading-xl text-[var(--color-text)]">
                    ${m.base_price.toLocaleString()}
                  </p>
                  <p className="caption">{m.pricing_model}</p>
                  <Button
                    onClick={() => router.push(`/dashboard/buyer/proposals?service=${m.service_id}&req=${reqId}`)}
                  >
                    Create Proposal
                  </Button>
                </div>
              </div>
            </Card>
          ))}
        </Stack>
      )}
    </div>
  );
}

function ScoreBar({ label, value }: { label: string; value: number }) {
  const pct = Math.round(value * 100);
  return (
    <div className="flex flex-col gap-0.5">
      <span className="caption">{label}</span>
      <div className="w-20 h-1.5 bg-[var(--color-surface-muted)] rounded-full overflow-hidden">
        <div
          className="h-full bg-[var(--color-primary)] rounded-full transition-all"
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}
