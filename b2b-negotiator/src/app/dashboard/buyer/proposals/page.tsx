"use client";

import { useEffect, useState, useCallback } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import {
  Button, Input, Textarea, Card, Badge, Alert, Stack, Grid,
  Spinner, PageHeader, Divider, Modal,
} from "@/ui-kit";
import api from "@/lib/api";
import { useAuth } from "@/stores/auth";

interface Version {
  version: number;
  proposed_by: string;
  price: number;
  timeline_days: number;
  payment_terms: string;
  created_at: string;
}

interface ProposalDetail {
  id: string;
  requirement_id: string;
  service_id: string;
  buyer_id: string;
  seller_id: string;
  status: string;
  current_version: number;
  max_rounds: number;
  rounds_remaining: number;
  rejection_reason: string | null;
  escalation_reason: string | null;
  versions: Version[];
}

interface Analysis {
  risk_score: number;
  risk_level: string;
  margin_score: number;
  margin_assessment: string;
  recommendation: string;
  suggested_actions: string[];
  justification: string;
  red_flags: { clause: string; issue: string; suggestion: string }[];
}

interface ProposalListItem {
  id: string;
  service_title: string;
  counterpart_name: string;
  status: string;
  price: number | null;
  updated_at: string;
}

const statusVariant: Record<string, "default" | "success" | "danger" | "warning" | "info"> = {
  DRAFT: "default", PROPOSAL_SENT: "info", COUNTERED: "warning",
  ACCEPTED: "success", REJECTED: "danger", ESCALATED: "danger",
  SIGNED: "success", CLOSED: "default",
};

export default function ProposalsPage() {
  const params = useSearchParams();
  const router = useRouter();
  const proposalId = params.get("id");
  const serviceId = params.get("service");
  const reqId = params.get("req");

  // If creating new proposal
  if (serviceId && reqId && !proposalId) {
    return <CreateProposalView serviceId={serviceId} reqId={reqId} />;
  }

  // If viewing a specific proposal
  if (proposalId) {
    return <ProposalDetailView proposalId={proposalId} />;
  }

  // Otherwise show list
  return <ProposalListView />;
}

// ── List View ────────────────────────────────────────────

function ProposalListView() {
  const router = useRouter();
  const [proposals, setProposals] = useState<ProposalListItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/proposals").then((r) => setProposals(r.data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>;

  return (
    <div className="fade-in">
      <PageHeader title="My Proposals" subtitle="All your deal negotiations" />

      {proposals.length === 0 ? (
        <Card className="mt-6">
          <p className="body-sm text-center py-8">No proposals yet.</p>
        </Card>
      ) : (
        <Stack gap="2" className="mt-6 stagger-in">
          {proposals.map((p) => (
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

// ── Create Proposal View ─────────────────────────────────

function CreateProposalView({ serviceId, reqId }: { serviceId: string; reqId: string }) {
  const router = useRouter();
  const [form, setForm] = useState({
    proposed_price: "",
    timeline_days: "",
    payment_terms: "NET-30",
    liability_clause: "Liability limited to total contract value.",
    termination_clause: "Either party may terminate with 30 days written notice.",
    special_terms: "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleCreate() {
    if (!form.proposed_price || !form.timeline_days) {
      setError("Price and timeline are required");
      return;
    }
    setLoading(true);
    setError("");
    try {
      const { data } = await api.post("/proposals", {
        requirement_id: reqId,
        service_id: serviceId,
        proposed_price: Number(form.proposed_price),
        timeline_days: Number(form.timeline_days),
        payment_terms: form.payment_terms,
        liability_clause: form.liability_clause,
        termination_clause: form.termination_clause,
        special_terms: form.special_terms || null,
      });
      // Send the proposal (AI analysis runs in background, don't block on it)
      try {
        await api.post(`/proposals/${data.id}/send`);
      } catch {
        // Send might timeout due to AI analysis — proposal is still created as DRAFT
      }
      router.push(`/dashboard/buyer/proposals?id=${data.id}`);
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string } } };
      setError(axiosErr?.response?.data?.detail ?? "Failed to create proposal. Check all fields.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="fade-in">
      <PageHeader title="Create Proposal" subtitle="Set your terms for this service" />

      <Card className="mt-6" title="Proposal Terms">
        <Stack gap="3">
          {error && <Alert variant="error" title={error} />}

          <Grid cols={1} colsMd={2} gap="3">
            <Input label="Proposed Price ($)" type="number" placeholder="50000" value={form.proposed_price} onChange={(e) => update("proposed_price", e.target.value)} />
            <Input label="Timeline (days)" type="number" placeholder="90" value={form.timeline_days} onChange={(e) => update("timeline_days", e.target.value)} />
          </Grid>

          <Input label="Payment Terms" value={form.payment_terms} onChange={(e) => update("payment_terms", e.target.value)} />
          <Textarea label="Liability Clause" rows={3} value={form.liability_clause} onChange={(e) => update("liability_clause", e.target.value)} />
          <Textarea label="Termination Clause" rows={3} value={form.termination_clause} onChange={(e) => update("termination_clause", e.target.value)} />
          <Textarea label="Special Terms (optional)" rows={2} value={form.special_terms} onChange={(e) => update("special_terms", e.target.value)} />

          <Button onClick={handleCreate} loading={loading} className="w-full">
            Send Proposal
          </Button>
        </Stack>
      </Card>
    </div>
  );
}

// ── Detail View with AI Advisor ──────────────────────────

function ProposalDetailView({ proposalId }: { proposalId: string }) {
  const router = useRouter();
  const currentUser = useAuth((s) => s.user);
  const [proposal, setProposal] = useState<ProposalDetail | null>(null);
  const [analysis, setAnalysis] = useState<Analysis | null>(null);
  const [loading, setLoading] = useState(true);
  const [counterOpen, setCounterOpen] = useState(false);
  const [actionLoading, setActionLoading] = useState("");

  const load = useCallback(() => {
    setLoading(true);
    Promise.all([
      api.get(`/proposals/${proposalId}`).then((r) => setProposal(r.data)),
      api.get(`/proposals/${proposalId}/analysis`).then((r) => setAnalysis(r.data)).catch(() => {}),
    ]).finally(() => setLoading(false));
  }, [proposalId]);

  useEffect(() => { load(); }, [load]);

  async function doAction(action: string, body?: object) {
    setActionLoading(action);
    try {
      await api.post(`/proposals/${proposalId}/${action}`, body ?? {});
      load();
    } finally {
      setActionLoading("");
    }
  }

  if (loading || !proposal) {
    return <div className="flex justify-center py-20"><Spinner size="lg" /></div>;
  }

  const latest = proposal.versions[proposal.versions.length - 1];

  // You can only act if:
  // 1. Status allows it (PROPOSAL_SENT or COUNTERED)
  // 2. The latest version was proposed by the OTHER party (not you)
  const isActiveStatus = ["PROPOSAL_SENT", "COUNTERED"].includes(proposal.status);
  const latestProposedByMe = latest.proposed_by === currentUser?.id;
  const canAct = isActiveStatus && !latestProposedByMe;
  const waitingForOther = isActiveStatus && latestProposedByMe;

  return (
    <div className="fade-in">
      <PageHeader
        title={`Proposal #${proposalId.slice(0, 8)}`}
        subtitle={`Status: ${proposal.status}`}
        actions={
          <Badge variant={statusVariant[proposal.status] ?? "default"} className="text-sm px-3 py-1.5">
            {proposal.status}
          </Badge>
        }
      />

      <Grid cols={1} colsLg={3} gap="4" className="mt-6">
        {/* Main content — 2 cols */}
        <div className="lg:col-span-2">
          <Stack gap="4">
            {/* Current terms */}
            <Card title={`Current Terms (v${proposal.current_version})`}>
              <Grid cols={1} colsMd={3} gap="3">
                <div>
                  <p className="caption">Price</p>
                  <p className="heading-lg text-[var(--color-text)]">${latest.price.toLocaleString()}</p>
                </div>
                <div>
                  <p className="caption">Timeline</p>
                  <p className="heading-lg text-[var(--color-text)]">{latest.timeline_days} days</p>
                </div>
                <div>
                  <p className="caption">Payment</p>
                  <p className="heading-lg text-[var(--color-text)]">{latest.payment_terms}</p>
                </div>
              </Grid>
            </Card>

            {/* Version timeline */}
            <Card title="Negotiation History">
              <Stack gap="2">
                {proposal.versions.map((v) => (
                  <div key={v.version} className="flex items-center gap-4 p-3 rounded-[var(--radius-sm)] hover:bg-[var(--color-surface-muted)] transition-colors">
                    <div className="w-8 h-8 rounded-full bg-[color-mix(in_srgb,var(--color-primary)_15%,transparent)] flex items-center justify-center body-sm font-bold text-[var(--color-primary)]">
                      v{v.version}
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <p className="body-sm font-medium">${v.price.toLocaleString()} · {v.payment_terms} · {v.timeline_days}d</p>
                        <Badge variant={v.proposed_by === proposal.buyer_id ? "info" : "warning"}>
                          {v.proposed_by === currentUser?.id ? "You" : v.proposed_by === proposal.buyer_id ? "Buyer" : "Seller"}
                        </Badge>
                      </div>
                      <p className="caption">{new Date(v.created_at).toLocaleDateString()}</p>
                    </div>
                  </div>
                ))}
              </Stack>
            </Card>

            {/* Rejection / Escalation reason */}
            {proposal.rejection_reason && (
              <Alert variant="error" title="Rejection Reason" description={proposal.rejection_reason} />
            )}
            {proposal.escalation_reason && (
              <Alert variant="warning" title="Escalation Reason" description={proposal.escalation_reason} />
            )}

            {/* Waiting state — you proposed, waiting for other party */}
            {waitingForOther && (
              <Alert variant="info" title="Waiting for Response" description="Your proposal has been sent. The other party needs to accept, counter, or reject." />
            )}

            {/* Actions — only when it's YOUR turn to respond */}
            {canAct && (
              <Card title="Your Turn — Respond to Proposal">
                <Stack direction="horizontal" gap="2">
                  <Button variant="primary" onClick={() => doAction("accept")} loading={actionLoading === "accept"}>Accept Terms</Button>
                  <Button variant="secondary" onClick={() => setCounterOpen(true)}>Counter-Propose</Button>
                  <Button variant="ghost" onClick={() => {
                    const reason = prompt("Reason for rejection:");
                    if (reason) doAction("reject", { reason });
                  }}>Reject</Button>
                  <Button variant="danger" onClick={() => {
                    const reason = prompt("Reason for escalation:");
                    if (reason) doAction("escalate", { reason });
                  }}>Escalate</Button>
                </Stack>
                <p className="caption mt-2">Rounds remaining: {proposal.rounds_remaining} of {proposal.max_rounds}</p>
              </Card>
            )}

            {/* Generate contract if accepted */}
            {proposal.status === "ACCEPTED" && (
              <Card>
                <Stack gap="2" align="center">
                  <p className="body-sm">This proposal has been accepted. Generate the contract to proceed to signing.</p>
                  <Button onClick={async () => {
                    await api.post(`/contracts/${proposalId}/generate`);
                    router.push("/dashboard/buyer/contracts");
                  }}>
                    Generate Contract
                  </Button>
                </Stack>
              </Card>
            )}
          </Stack>
        </div>

        {/* AI Advisor panel — 1 col */}
        <div>
          <Card title="AI Negotiation Advisor" className="sticky top-4">
            {analysis ? (
              <Stack gap="3">
                {/* Risk score */}
                <div>
                  <div className="flex items-center justify-between mb-1">
                    <span className="caption">Risk Score</span>
                    <Badge variant={analysis.risk_level === "low" ? "success" : analysis.risk_level === "medium" ? "warning" : "danger"}>
                      {analysis.risk_score}/100
                    </Badge>
                  </div>
                  <div className="w-full h-2 bg-[var(--color-surface-muted)] rounded-full overflow-hidden">
                    <div
                      className="h-full rounded-full transition-all"
                      style={{
                        width: `${analysis.risk_score}%`,
                        backgroundColor: analysis.risk_score < 30 ? "var(--color-success)" : analysis.risk_score < 60 ? "var(--color-warning)" : "var(--color-danger)",
                      }}
                    />
                  </div>
                </div>

                {/* Margin */}
                <div>
                  <span className="caption">Margin</span>
                  <p className="body-sm font-medium">{analysis.margin_score.toFixed(1)}% — {analysis.margin_assessment.replace("_", " ")}</p>
                </div>

                <Divider />

                {/* Recommendation */}
                <div>
                  <span className="caption">Recommendation</span>
                  <Badge
                    variant={analysis.recommendation === "ACCEPT" ? "success" : analysis.recommendation === "ESCALATE" ? "danger" : "warning"}
                    className="mt-1 block w-fit"
                  >
                    {analysis.recommendation}
                  </Badge>
                  <p className="caption mt-2">{analysis.justification}</p>
                </div>

                {/* Suggestions */}
                {analysis.suggested_actions.length > 0 && (
                  <div>
                    <span className="caption">Suggested Actions</span>
                    <ul className="mt-1 space-y-1">
                      {analysis.suggested_actions.map((a, i) => (
                        <li key={i} className="caption flex items-start gap-1">
                          <span className="text-[var(--color-primary)]">•</span> {a}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Red flags */}
                {analysis.red_flags.length > 0 && (
                  <div>
                    <span className="caption">Red Flags</span>
                    {analysis.red_flags.map((f, i) => (
                      <Alert key={i} variant="warning" title={f.clause} description={f.issue} className="mt-1" />
                    ))}
                  </div>
                )}
              </Stack>
            ) : (
              <p className="caption">AI analysis not available.</p>
            )}
          </Card>
        </div>
      </Grid>

      {/* Counter modal */}
      <CounterModal
        open={counterOpen}
        onClose={() => setCounterOpen(false)}
        latest={latest}
        onSubmit={async (data) => {
          await doAction("counter", data);
          setCounterOpen(false);
        }}
      />
    </div>
  );
}

// ── Counter Modal ────────────────────────────────────────

function CounterModal({
  open, onClose, latest, onSubmit,
}: {
  open: boolean;
  onClose: () => void;
  latest: Version;
  onSubmit: (data: object) => Promise<void>;
}) {
  const [form, setForm] = useState({
    proposed_price: String(latest.price),
    timeline_days: String(latest.timeline_days),
    payment_terms: latest.payment_terms,
    liability_clause: "Liability limited to total contract value.",
    termination_clause: "Either party may terminate with 30 days written notice.",
    special_terms: "",
  });
  const [loading, setLoading] = useState(false);

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit() {
    setLoading(true);
    await onSubmit({
      proposed_price: Number(form.proposed_price),
      timeline_days: Number(form.timeline_days),
      payment_terms: form.payment_terms,
      liability_clause: form.liability_clause,
      termination_clause: form.termination_clause,
      special_terms: form.special_terms || null,
    });
    setLoading(false);
  }

  return (
    <Modal open={open} onClose={onClose} title="Counter-Proposal" allowContentOverflow>
      <Stack gap="3">
        <Grid cols={1} colsMd={2} gap="2">
          <Input label="Price ($)" type="number" value={form.proposed_price} onChange={(e) => update("proposed_price", e.target.value)} />
          <Input label="Timeline (days)" type="number" value={form.timeline_days} onChange={(e) => update("timeline_days", e.target.value)} />
        </Grid>
        <Input label="Payment Terms" value={form.payment_terms} onChange={(e) => update("payment_terms", e.target.value)} />
        <Textarea label="Liability Clause" rows={2} value={form.liability_clause} onChange={(e) => update("liability_clause", e.target.value)} />
        <Textarea label="Termination Clause" rows={2} value={form.termination_clause} onChange={(e) => update("termination_clause", e.target.value)} />
        <Button onClick={handleSubmit} loading={loading} className="w-full">
          Send Counter-Proposal
        </Button>
      </Stack>
    </Modal>
  );
}
