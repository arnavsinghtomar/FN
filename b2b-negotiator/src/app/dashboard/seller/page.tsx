"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Card, Badge, Button, Stack, Grid, Skeleton, PageHeader, Avatar } from "@/ui-kit";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid,
  PieChart, Pie, Cell, LineChart, Line,
} from "recharts";
import api from "@/lib/api";

const statusVariant: Record<string, "default" | "success" | "danger" | "warning" | "info"> = {
  DRAFT: "default", PROPOSAL_SENT: "info", COUNTERED: "warning",
  ACCEPTED: "success", REJECTED: "danger", ESCALATED: "danger",
  SIGNED: "success", CLOSED: "default",
};

const PIE_COLORS = ["#e67e22", "#f39c12", "#d35400", "#27ae60", "#c0392b", "#2980b9"];

const revenueData = [
  { month: "Jan", revenue: 18000 }, { month: "Feb", revenue: 32000 }, { month: "Mar", revenue: 24000 },
  { month: "Apr", revenue: 45000 }, { month: "May", revenue: 38000 }, { month: "Jun", revenue: 52000 },
  { month: "Jul", revenue: 61000 }, { month: "Aug", revenue: 48000 }, { month: "Sep", revenue: 72000 },
  { month: "Oct", revenue: 84000 }, { month: "Nov", revenue: 68000 }, { month: "Dec", revenue: 95000 },
];

const dealsMonthly = [
  { month: "Jan", deals: 2 }, { month: "Feb", deals: 4 }, { month: "Mar", deals: 3 },
  { month: "Apr", deals: 6 }, { month: "May", deals: 5 }, { month: "Jun", deals: 8 },
  { month: "Jul", deals: 7 }, { month: "Aug", deals: 9 }, { month: "Sep", deals: 8 },
  { month: "Oct", deals: 12 }, { month: "Nov", deals: 10 }, { month: "Dec", deals: 13 },
];

interface Proposal {
  id: string;
  service_title: string;
  counterpart_name: string;
  status: string;
  current_version: number;
  price: number | null;
  created_at: string;
  updated_at: string;
}

export default function SellerDashboard() {
  const router = useRouter();
  const [services, setServices] = useState<{ total: number }>({ total: 0 });
  const [proposals, setProposals] = useState<Proposal[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get("/services/me").then((r) => setServices({ total: r.data.total })),
      api.get("/proposals").then((r) => setProposals(r.data)),
    ]).finally(() => setLoading(false));
  }, []);

  const incoming = proposals.filter((p) => p.status === "PROPOSAL_SENT").length;
  const negotiating = proposals.filter((p) => p.status === "COUNTERED").length;
  const accepted = proposals.filter((p) => ["ACCEPTED", "SIGNED"].includes(p.status)).length;
  const closed = proposals.filter((p) => p.status === "CLOSED").length;
  const active = proposals.filter((p) => !["REJECTED", "CLOSED"].includes(p.status)).length;
  const revenue = proposals.filter((p) => ["ACCEPTED", "SIGNED", "CLOSED"].includes(p.status)).reduce((s, p) => s + (p.price ?? 0), 0);
  const totalDeals = dealsMonthly.reduce((s, d) => s + d.deals, 0);
  const avgDealSize = revenue / Math.max(accepted + closed, 1);
  const uniqueClients = new Set(proposals.map((p) => p.counterpart_name)).size;

  const statusBreakdown = Object.entries(
    proposals.reduce<Record<string, number>>((acc, p) => { acc[p.status] = (acc[p.status] || 0) + 1; return acc; }, {})
  ).map(([name, value]) => ({ name, value }));

  const actionRequired = proposals.filter((p) => p.status === "PROPOSAL_SENT" || p.status === "COUNTERED");

  if (loading) {
    return <Stack gap="4"><Skeleton variant="rect" height={40} width="50%" /><Grid cols={1} colsMd={4} gap="3">{[1, 2, 3, 4].map((i) => <Skeleton key={i} variant="rect" height={100} />)}</Grid></Stack>;
  }

  return (
    <div className="fade-in">
      <PageHeader
        title="Seller Dashboard"
        subtitle="Track your services, revenue, and client engagements"
        actions={<Button onClick={() => router.push("/dashboard/seller/new-service")}>+ New Service</Button>}
      />

      {/* Top stat cards */}
      <Grid cols={2} colsMd={4} gap="3" className="mt-6 stagger-in">
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Active Listings</p>
          <p className="heading-xl text-[var(--color-text)]">{services.total}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Total Revenue</p>
          <p className="heading-xl text-[var(--color-primary)]">${revenue.toLocaleString()}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Active Deals</p>
          <p className="heading-xl text-[var(--color-text)]">{active}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Deals This Year</p>
          <p className="heading-xl text-[var(--color-text)]">{totalDeals}</p>
        </div>
      </Grid>

      {/* Second row */}
      <Grid cols={2} colsMd={4} gap="3" className="mt-3 stagger-in">
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Incoming</p>
          <p className="heading-lg text-[var(--color-warning)]">{incoming}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Negotiating</p>
          <p className="heading-lg text-[var(--color-text)]">{negotiating}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Unique Clients</p>
          <p className="heading-lg text-[var(--color-text)]">{uniqueClients}</p>
        </div>
        <div className="glass-stat rounded-[var(--radius-md)] p-4">
          <p className="caption">Avg Deal Size</p>
          <p className="heading-lg text-[var(--color-text)]">${avgDealSize.toLocaleString(undefined, { maximumFractionDigits: 0 })}</p>
        </div>
      </Grid>

      {/* Charts */}
      <Grid cols={1} colsMd={2} gap="4" className="mt-6">
        <Card title="Monthly Revenue (2026)">
          <div style={{ width: "100%", height: 240 }}>
            <ResponsiveContainer>
              <LineChart data={revenueData}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                <XAxis dataKey="month" tick={{ fill: "var(--color-text-muted)", fontSize: 11 }} />
                <YAxis tick={{ fill: "var(--color-text-muted)", fontSize: 11 }} tickFormatter={(v) => `$${v / 1000}k`} />
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: "var(--radius-sm)", color: "var(--color-text)" }} formatter={(v: number) => [`$${v.toLocaleString()}`, "Revenue"]} />
                <Line type="monotone" dataKey="revenue" stroke="var(--color-primary)" strokeWidth={2} dot={{ fill: "var(--color-primary)", r: 3 }} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </Card>

        <Card title="Deals Closed Per Month (2026)">
          <div style={{ width: "100%", height: 240 }}>
            <ResponsiveContainer>
              <BarChart data={dealsMonthly}>
                <CartesianGrid strokeDasharray="3 3" stroke="var(--color-border)" />
                <XAxis dataKey="month" tick={{ fill: "var(--color-text-muted)", fontSize: 11 }} />
                <YAxis tick={{ fill: "var(--color-text-muted)", fontSize: 11 }} />
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: "var(--radius-sm)", color: "var(--color-text)" }} />
                <Bar dataKey="deals" fill="var(--color-primary)" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </Grid>

      {/* Pipeline + action required */}
      <Grid cols={1} colsMd={3} gap="4" className="mt-6">
        <Card title="Deal Pipeline">
          <div style={{ width: "100%", height: 200 }}>
            <ResponsiveContainer>
              <PieChart>
                <Pie data={statusBreakdown} dataKey="value" nameKey="name" cx="50%" cy="50%" outerRadius={70} label={({ name, value }) => `${name}: ${value}`}>
                  {statusBreakdown.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                </Pie>
                <Tooltip contentStyle={{ backgroundColor: "var(--color-surface)", border: "1px solid var(--color-border)", borderRadius: "var(--radius-sm)", color: "var(--color-text)" }} />
              </PieChart>
            </ResponsiveContainer>
          </div>
          <div className="flex flex-wrap gap-2 mt-2 justify-center">
            {statusBreakdown.map((s) => (
              <Badge key={s.name} variant={statusVariant[s.name] ?? "default"}>{s.name}: {s.value}</Badge>
            ))}
          </div>
        </Card>

        <div className="md:col-span-2">
          <Card title={`Requires Your Action (${actionRequired.length})`}>
            {actionRequired.length === 0 ? (
              <p className="body-sm text-center py-6 text-[var(--color-text-muted)]">All caught up!</p>
            ) : (
              <Stack gap="2">
                {actionRequired.slice(0, 6).map((p) => (
                  <div key={p.id} className="flex items-center justify-between p-3 rounded-[var(--radius-sm)] hover:bg-[var(--color-surface-muted)] transition-colors cursor-pointer" onClick={() => router.push(`/dashboard/seller/proposals?id=${p.id}`)}>
                    <div className="flex items-center gap-3">
                      <Avatar size="sm" initials={p.counterpart_name.slice(0, 2).toUpperCase()} />
                      <div>
                        <p className="body-sm font-medium text-[var(--color-text)]">{p.counterpart_name}</p>
                        <p className="caption">{p.service_title}</p>
                      </div>
                    </div>
                    <div className="flex items-center gap-2">
                      {p.price && <span className="body-sm font-medium">${p.price.toLocaleString()}</span>}
                      <Badge variant={statusVariant[p.status] ?? "default"}>{p.status}</Badge>
                    </div>
                  </div>
                ))}
              </Stack>
            )}
          </Card>
        </div>
      </Grid>

      {/* All proposals */}
      <h2 className="heading-lg text-[var(--color-text)] mt-8 mb-3">All Proposals ({proposals.length})</h2>
      <Stack gap="2" className="stagger-in">
        {proposals.slice(0, 12).map((p) => (
          <Card key={p.id} className="cursor-pointer" onClick={() => router.push(`/dashboard/seller/proposals?id=${p.id}`)}>
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <Avatar size="sm" initials={p.counterpart_name.slice(0, 2).toUpperCase()} />
                <div>
                  <p className="body-sm font-medium text-[var(--color-text)]">{p.service_title}</p>
                  <p className="caption">from {p.counterpart_name} · v{p.current_version} · {new Date(p.updated_at).toLocaleDateString()}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                {p.price && <span className="body-sm font-medium">${p.price.toLocaleString()}</span>}
                <Badge variant={statusVariant[p.status] ?? "default"}>{p.status}</Badge>
              </div>
            </div>
          </Card>
        ))}
      </Stack>
    </div>
  );
}
