"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Card, Badge, Button, Stack, Grid, Skeleton, PageHeader } from "@/ui-kit";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";
import api from "@/lib/api";

interface Proposal {
  id: string;
  service_title: string;
  counterpart_name: string;
  status: string;
  price: number | null;
  updated_at: string;
}

interface ServiceItem {
  id: string;
  title: string;
  category: string;
  base_price: number;
  pricing_model: string;
  regions: string[];
  certifications: string[];
  seller: { id: string; company_name: string } | null;
}

const statusVariant: Record<string, "default" | "success" | "danger" | "warning" | "info"> = {
  DRAFT: "default", PROPOSAL_SENT: "info", COUNTERED: "warning",
  ACCEPTED: "success", REJECTED: "danger", ESCALATED: "danger",
  SIGNED: "success", CLOSED: "default",
};

// Dummy monthly deals data for the chart
const dealsChartData = [
  { month: "Jan", deals: 3 }, { month: "Feb", deals: 5 }, { month: "Mar", deals: 4 },
  { month: "Apr", deals: 7 }, { month: "May", deals: 6 }, { month: "Jun", deals: 9 },
  { month: "Jul", deals: 8 }, { month: "Aug", deals: 11 }, { month: "Sep", deals: 10 },
  { month: "Oct", deals: 14 }, { month: "Nov", deals: 12 }, { month: "Dec", deals: 16 },
];

const SECTORS = ["Cloud Services", "Security", "Data Analytics", "Marketing", "IT Consulting", "HR Services", "Technology"];

export default function BuyerDashboard() {
  const router = useRouter();
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [services, setServices] = useState<ServiceItem[]>([]);
  const [activeSector, setActiveSector] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/proposals").then((r) => setProposals(r.data)),
      api.get("/services?limit=100").then((r) => setServices(r.data.items || [])),
    ]).finally(() => setLoading(false));
  }, []);

  const active = proposals.filter((p) => !["REJECTED", "CLOSED"].includes(p.status)).length;
  const signed = proposals.filter((p) => ["SIGNED", "CLOSED"].includes(p.status)).length;
  const totalValue = proposals.filter((p) => ["ACCEPTED", "SIGNED"].includes(p.status)).reduce((sum, p) => sum + (p.price ?? 0), 0);
  const totalDeals = dealsChartData.reduce((s, d) => s + d.deals, 0);

  // Group services by sector
  const sectorCounts: Record<string, number> = {};
  services.forEach((s) => { sectorCounts[s.category] = (sectorCounts[s.category] || 0) + 1; });

  const filteredServices = activeSector
    ? services.filter((s) => s.category === activeSector)
    : services;

  if (loading) {
    return (
      <Stack gap="4">
        <Skeleton variant="rect" height={40} width="50%" />
        <Grid cols={1} colsMd={4} gap="3">
          {[1, 2, 3, 4].map((i) => <Skeleton key={i} variant="rect" height={100} />)}
        </Grid>
      </Stack>
    );
  }

  return (
    <div className="fade-in">
      <PageHeader
        title="Buyer Dashboard"
        subtitle="Discover services, manage deals, and track contracts"
        actions={
          <Button onClick={() => router.push("/dashboard/buyer/new-requirement")}>
            + New Requirement
          </Button>
        }
      />

      {/* Stat cards */}
      <Grid cols={2} colsMd={4} gap="3" className="mt-6 stagger-in">
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Active Deals</p>
          <p className="heading-xl text-[var(--color-text)]">{active}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Signed Contracts</p>
          <p className="heading-xl text-[var(--color-text)]">{signed}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Total Value</p>
          <p className="heading-xl text-[var(--color-text)]">${totalValue.toLocaleString()}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Deals This Year</p>
          <p className="heading-xl text-[var(--color-text)]">{totalDeals}</p>
        </div>
      </Grid>

      {/* Deals closed chart */}
      <Card title="Deals Closed Per Month (2026)" className="mt-6">
        <div style={{ width: "100%", height: 260 }}>
          <ResponsiveContainer>
            <BarChart data={dealsChartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
              <XAxis dataKey="month" tick={{ fill: "var(--color-text-muted)", fontSize: 12 }} />
              <YAxis tick={{ fill: "var(--color-text-muted)", fontSize: 12 }} />
              <Tooltip
                contentStyle={{
                  backgroundColor: "var(--color-surface)",
                  border: "1px solid var(--color-border)",
                  borderRadius: "var(--radius-sm)",
                  color: "var(--color-text)",
                }}
              />
              <Bar dataKey="deals" fill="var(--color-primary)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </Card>

      {/* Explore services by sector */}
      <h2 className="heading-lg text-[var(--color-text)] mt-8 mb-3">Explore Services by Sector</h2>

      {/* Sector pills */}
      <div className="flex flex-wrap gap-2 mb-4">
        <button
          onClick={() => setActiveSector(null)}
          className={`px-3 py-1.5 rounded-full body-sm font-medium transition-all cursor-pointer ${
            !activeSector ? "pill-active" : "bg-[var(--color-surface)] text-[var(--color-text)] border border-[var(--color-border)] hover:border-[var(--color-primary)]"
          }`}
        >
          All ({services.length})
        </button>
        {SECTORS.map((sector) => (
          <button
            key={sector}
            onClick={() => setActiveSector(sector === activeSector ? null : sector)}
            className={`px-3 py-1.5 rounded-full body-sm font-medium transition-all cursor-pointer ${
              activeSector === sector ? "pill-active" : "bg-[var(--color-surface)] text-[var(--color-text)] border border-[var(--color-border)] hover:border-[var(--color-primary)]"
            }`}
          >
            {sector} ({sectorCounts[sector] || 0})
          </button>
        ))}
      </div>

      {/* Service cards */}
      <Grid cols={1} colsMd={2} colsLg={3} gap="3" className="stagger-in">
        {filteredServices.slice(0, 9).map((svc) => (
          <Card key={svc.id} className="cursor-pointer" onClick={() => router.push(`/dashboard/buyer/service?seller=${svc.seller?.id ?? ""}`)}>
            <div className="flex flex-col gap-2">
              <div className="flex items-start justify-between">
                <div>
                  <p className="body-sm font-medium text-[var(--color-text)]">{svc.title}</p>
                  <p className="caption">{svc.seller?.company_name}</p>
                </div>
                <Badge variant="info">{svc.category}</Badge>
              </div>
              <div className="flex items-center justify-between">
                <p className="body-sm font-medium text-[var(--color-primary)]">
                  ${svc.base_price.toLocaleString()}
                  <span className="caption font-normal"> / {svc.pricing_model}</span>
                </p>
              </div>
              <div className="flex flex-wrap gap-1">
                {svc.certifications.slice(0, 3).map((c) => (
                  <Badge key={c} variant="success" className="text-[10px]">{c}</Badge>
                ))}
                {svc.regions.slice(0, 2).map((r) => (
                  <Badge key={r} variant="default" className="text-[10px]">{r}</Badge>
                ))}
              </div>
            </div>
          </Card>
        ))}
      </Grid>

      {/* Recent proposals */}
      <h2 className="heading-lg text-[var(--color-text)] mt-8 mb-3">Recent Proposals</h2>
      {proposals.length === 0 ? (
        <Card><p className="body-sm text-center py-8">No proposals yet. Create a requirement to get started.</p></Card>
      ) : (
        <Stack gap="2" className="stagger-in">
          {proposals.slice(0, 5).map((p) => (
            <Card key={p.id} className="cursor-pointer" onClick={() => router.push(`/dashboard/buyer/proposals?id=${p.id}`)}>
              <div className="flex items-center justify-between">
                <div>
                  <p className="body-sm font-medium text-[var(--color-text)]">{p.service_title}</p>
                  <p className="caption">{p.counterpart_name}</p>
                </div>
                <div className="flex items-center gap-3">
                  {p.price && <span className="body-sm font-medium">${p.price.toLocaleString()}</span>}
                  <Badge variant={statusVariant[p.status] ?? "default"}>{p.status}</Badge>
                </div>
              </div>
            </Card>
          ))}
        </Stack>
      )}
    </div>
  );
}
