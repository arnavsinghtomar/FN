"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button, Input, Textarea, Select, Card, Alert, Stack, Grid, PageHeader } from "@/ui-kit";
import api from "@/lib/api";

const categoryOptions = [
  { value: "Cloud Services", label: "Cloud Services" },
  { value: "IT Consulting", label: "IT Consulting" },
  { value: "Security", label: "Security" },
  { value: "Marketing", label: "Marketing" },
  { value: "Data Analytics", label: "Data Analytics" },
  { value: "HR Services", label: "HR Services" },
];

const pricingOptions = [
  { value: "fixed", label: "Fixed Price" },
  { value: "hourly", label: "Hourly Rate" },
  { value: "monthly", label: "Monthly Retainer" },
];

export default function NewServicePage() {
  const router = useRouter();
  const [form, setForm] = useState({
    title: "", category: "Cloud Services", subcategory: "",
    description: "", base_price: "", pricing_model: "fixed",
    timeline_min_days: "", timeline_max_days: "",
    regions: "North America", certifications: "",
    tier_name: "Standard", tier_price: "", tier_desc: "",
    default_liability: "Liability capped at 2x contract value.",
    default_termination: "Either party may terminate with 30 days written notice.",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError("");
    try {
      await api.post("/services", {
        title: form.title,
        category: form.category,
        subcategory: form.subcategory,
        description: form.description,
        base_price: Number(form.base_price),
        pricing_model: form.pricing_model,
        timeline_min_days: Number(form.timeline_min_days),
        timeline_max_days: Number(form.timeline_max_days),
        regions: form.regions.split(",").map((s) => s.trim()).filter(Boolean),
        certifications: form.certifications.split(",").map((s) => s.trim()).filter(Boolean),
        tiers: [{
          name: form.tier_name,
          price: Number(form.tier_price || form.base_price),
          description: form.tier_desc || form.title,
        }],
        default_liability: form.default_liability,
        default_termination: form.default_termination,
      });
      router.push("/dashboard/seller/services");
    } catch {
      setError("Failed to create service. Ensure description is at least 100 characters.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="fade-in">
      <PageHeader title="Create Service Listing" subtitle="List a new service on the marketplace" />

      <form onSubmit={handleSubmit}>
        <Stack gap="4" className="mt-6">
          {error && <Alert variant="error" title={error} />}

          <Card title="Service Details">
            <Stack gap="3">
              <Input label="Title" placeholder="Enterprise Cloud Migration" value={form.title} onChange={(e) => update("title", e.target.value)} required />
              <Grid cols={1} colsMd={2} gap="3">
                <Select label="Category" options={categoryOptions} value={form.category} onChange={(e) => update("category", e.target.value)} />
                <Input label="Subcategory" placeholder="Cloud Migration" value={form.subcategory} onChange={(e) => update("subcategory", e.target.value)} required />
              </Grid>
              <Textarea label="Description (min 100 chars)" placeholder="Detailed description of your service..." rows={5} value={form.description} onChange={(e) => update("description", e.target.value)} required />
            </Stack>
          </Card>

          <Card title="Pricing">
            <Grid cols={1} colsMd={3} gap="3">
              <Input label="Base Price ($)" type="number" placeholder="45000" value={form.base_price} onChange={(e) => update("base_price", e.target.value)} required />
              <Select label="Pricing Model" options={pricingOptions} value={form.pricing_model} onChange={(e) => update("pricing_model", e.target.value)} />
              <Input label="Tier Name" placeholder="Standard" value={form.tier_name} onChange={(e) => update("tier_name", e.target.value)} />
            </Grid>
          </Card>

          <Card title="Delivery & Availability">
            <Grid cols={1} colsMd={2} gap="3">
              <Input label="Min Timeline (days)" type="number" placeholder="60" value={form.timeline_min_days} onChange={(e) => update("timeline_min_days", e.target.value)} required />
              <Input label="Max Timeline (days)" type="number" placeholder="120" value={form.timeline_max_days} onChange={(e) => update("timeline_max_days", e.target.value)} required />
              <Input label="Regions (comma-separated)" placeholder="North America, Europe" value={form.regions} onChange={(e) => update("regions", e.target.value)} />
              <Input label="Certifications (comma-separated)" placeholder="SOC2, ISO27001" value={form.certifications} onChange={(e) => update("certifications", e.target.value)} />
            </Grid>
          </Card>

          <Card title="Default Contract Terms">
            <Stack gap="3">
              <Textarea label="Liability Clause" rows={2} value={form.default_liability} onChange={(e) => update("default_liability", e.target.value)} />
              <Textarea label="Termination Clause" rows={2} value={form.default_termination} onChange={(e) => update("default_termination", e.target.value)} />
            </Stack>
          </Card>

          <Button type="submit" loading={loading} className="w-full">
            Publish Service Listing
          </Button>
        </Stack>
      </form>
    </div>
  );
}
