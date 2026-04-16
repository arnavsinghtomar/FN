"use client";

import { useEffect, useState, useRef } from "react";
import { useSearchParams, useRouter } from "next/navigation";
import {
  Card, Badge, Button, Stack, Grid, Spinner, Alert,
  PageHeader, Divider, Avatar, Tooltip,
} from "@/ui-kit";
import { useAuth } from "@/stores/auth";
import api from "@/lib/api";

interface Seller {
  id: string;
  name: string;
  company_name: string;
  industry: string;
  company_description: string | null;
  company_website: string | null;
  team_size: string | null;
  founded_year: number | null;
  headquarters: string | null;
  avg_response_hours: number | null;
  total_deals_completed: number;
  average_rating: number | null;
}

interface ServiceTier {
  id: string;
  name: string;
  price: number;
  description: string;
}

interface ServiceDetail {
  id: string;
  title: string;
  category: string;
  subcategory: string;
  description: string;
  base_price: number;
  pricing_model: string;
  timeline_min_days: number;
  timeline_max_days: number;
  regions: string[];
  certifications: string[];
  tiers: ServiceTier[];
}

interface ChatMessage {
  id: string;
  sender_id: string;
  content: string;
  is_mine: boolean;
  created_at: string;
}

export default function ServiceDetailPage() {
  const params = useSearchParams();
  const router = useRouter();
  const user = useAuth((s) => s.user);
  const sellerId = params.get("seller");
  const [seller, setSeller] = useState<Seller | null>(null);
  const [services, setServices] = useState<ServiceDetail[]>([]);
  const [loading, setLoading] = useState(true);
  const [chatOpen, setChatOpen] = useState(false);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState("");
  const [chatLoading, setChatLoading] = useState(false);
  const chatEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!sellerId) return;
    api.get(`/services/seller/${sellerId}`)
      .then((r) => {
        setSeller(r.data.seller);
        setServices(r.data.services);
      })
      .finally(() => setLoading(false));
  }, [sellerId]);

  // Load chat messages
  useEffect(() => {
    if (chatOpen && sellerId) {
      api.get(`/messages/conversation/${sellerId}`)
        .then((r) => setMessages(r.data))
        .catch(() => {});
    }
  }, [chatOpen, sellerId]);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function sendMessage() {
    if (!chatInput.trim() || !sellerId) return;
    setChatLoading(true);
    try {
      await api.post("/messages", { receiver_id: sellerId, content: chatInput });
      setChatInput("");
      const { data } = await api.get(`/messages/conversation/${sellerId}`);
      setMessages(data);
    } catch {} finally { setChatLoading(false); }
  }

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>;
  if (!seller) return <Alert variant="error" title="Seller not found" />;

  const stars = seller.average_rating ? "★".repeat(Math.round(seller.average_rating)) + "☆".repeat(5 - Math.round(seller.average_rating)) : "No ratings";

  return (
    <div className="fade-in">
      <PageHeader
        title={seller.company_name}
        subtitle={seller.industry}
        actions={
          <div className="flex gap-2">
            <Button variant="secondary" onClick={() => setChatOpen(!chatOpen)}>
              {chatOpen ? "Close Chat" : "Message Seller"}
            </Button>
            <Button variant="secondary" onClick={() => router.back()}>Back</Button>
          </div>
        }
      />

      <Grid cols={1} colsLg={3} gap="4" className="mt-6">
        {/* Left — company info */}
        <div className="lg:col-span-2">
          <Stack gap="4" className="stagger-in">
            {/* Company overview card */}
            <Card>
              <div className="flex items-start gap-4">
                <Avatar size="lg" initials={seller.company_name.slice(0, 2).toUpperCase()} />
                <div className="flex-1">
                  <h2 className="heading-lg text-[var(--color-text)]">{seller.company_name}</h2>
                  <p className="caption">{seller.name} · {seller.industry}</p>
                  <div className="flex flex-wrap gap-4 mt-3">
                    <div>
                      <p className="caption">Rating</p>
                      <p className="body-sm font-medium text-[var(--color-primary)]">{stars} {seller.average_rating?.toFixed(1)}</p>
                    </div>
                    <div>
                      <p className="caption">Deals Completed</p>
                      <p className="body-sm font-medium">{seller.total_deals_completed}</p>
                    </div>
                    <div>
                      <p className="caption">Team Size</p>
                      <p className="body-sm font-medium">{seller.team_size ?? "N/A"}</p>
                    </div>
                    <div>
                      <p className="caption">Founded</p>
                      <p className="body-sm font-medium">{seller.founded_year ?? "N/A"}</p>
                    </div>
                    <div>
                      <p className="caption">Response Time</p>
                      <p className="body-sm font-medium">{seller.avg_response_hours ? `~${seller.avg_response_hours}h` : "N/A"}</p>
                    </div>
                    <div>
                      <p className="caption">HQ</p>
                      <p className="body-sm font-medium">{seller.headquarters ?? "N/A"}</p>
                    </div>
                  </div>
                </div>
              </div>
            </Card>

            {/* About */}
            <Card title="About the Company">
              <p className="body-sm" style={{ lineHeight: 1.7 }}>
                {seller.company_description ?? "No description provided."}
              </p>
            </Card>

            {/* Services */}
            <h2 className="heading-lg text-[var(--color-text)]">Services ({services.length})</h2>

            {services.map((svc) => (
              <Card key={svc.id} title={svc.title} description={`${svc.category} · ${svc.subcategory}`}>
                <p className="body-sm mb-4" style={{ lineHeight: 1.6 }}>{svc.description}</p>

                {/* Pricing tiers */}
                <Grid cols={1} colsMd={3} gap="2">
                  {svc.tiers.map((tier) => (
                    <div key={tier.id} className="glass-stat rounded-[var(--radius-md)] p-3">
                      <p className="body-sm font-medium text-[var(--color-text)]">{tier.name}</p>
                      <p className="heading-lg text-[var(--color-primary)]">${tier.price.toLocaleString()}</p>
                      <p className="caption mt-1">{tier.description}</p>
                    </div>
                  ))}
                </Grid>

                <Divider className="my-4" />

                <div className="flex flex-wrap gap-2 mb-3">
                  {svc.certifications.map((c) => <Badge key={c} variant="success">{c}</Badge>)}
                  {svc.regions.map((r) => <Badge key={r} variant="default">{r}</Badge>)}
                  <Badge variant="info">{svc.pricing_model}</Badge>
                  <Badge variant="warning">{svc.timeline_min_days}-{svc.timeline_max_days} days</Badge>
                </div>

                <Button size="sm" onClick={() => router.push("/dashboard/buyer/new-requirement")}>
                  Create Requirement for This Service
                </Button>
              </Card>
            ))}
          </Stack>
        </div>

        {/* Right — chat panel */}
        <div>
          <Card title="Quick Stats" className="mb-4">
            <Stack gap="2">
              <div className="flex justify-between">
                <span className="caption">Deals Completed</span>
                <span className="body-sm font-medium">{seller.total_deals_completed}</span>
              </div>
              <div className="flex justify-between">
                <span className="caption">Avg Rating</span>
                <span className="body-sm font-medium">{seller.average_rating?.toFixed(1) ?? "N/A"}/5.0</span>
              </div>
              <div className="flex justify-between">
                <span className="caption">Services Listed</span>
                <span className="body-sm font-medium">{services.length}</span>
              </div>
              <div className="flex justify-between">
                <span className="caption">Avg Response</span>
                <span className="body-sm font-medium">{seller.avg_response_hours ?? "N/A"}h</span>
              </div>
            </Stack>
          </Card>

          {/* Chat */}
          {chatOpen && (
            <Card title={`Chat with ${seller.company_name}`} className="sticky top-4">
              <div className="h-64 overflow-y-auto mb-3 space-y-2 p-1">
                {messages.length === 0 ? (
                  <p className="caption text-center py-8">No messages yet. Start the conversation!</p>
                ) : (
                  messages.map((m) => (
                    <div key={m.id} className={`flex ${m.is_mine ? "justify-end" : "justify-start"}`}>
                      <div className={`max-w-[80%] px-3 py-2 rounded-[var(--radius-md)] body-sm ${
                        m.is_mine
                          ? "bg-[var(--color-primary)] text-[var(--color-button-text)]"
                          : "bg-[var(--color-surface-muted)] text-[var(--color-text)]"
                      }`}>
                        {m.content}
                      </div>
                    </div>
                  ))
                )}
                <div ref={chatEndRef} />
              </div>
              <form onSubmit={(e) => { e.preventDefault(); sendMessage(); }} className="flex gap-2">
                <input
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  placeholder="Type a message..."
                  className="flex-1 px-3 py-2 bg-[var(--color-surface)] border border-[var(--color-border)] rounded-[var(--radius-sm)] body-sm text-[var(--color-text)] placeholder:text-[var(--color-text-muted)] focus:outline-none focus:border-[var(--color-primary)]"
                />
                <Button type="submit" size="sm" disabled={!chatInput.trim() || chatLoading}>Send</Button>
              </form>
            </Card>
          )}
        </div>
      </Grid>
    </div>
  );
}
