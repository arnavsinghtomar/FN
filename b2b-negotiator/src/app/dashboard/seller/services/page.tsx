"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { Card, Badge, Button, Stack, Spinner, PageHeader, DataTable } from "@/ui-kit";
import api from "@/lib/api";

export default function SellerServicesPage() {
  const router = useRouter();
  const [services, setServices] = useState<Record<string, unknown>[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get("/services/me").then((r) => setServices(r.data.items)).finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>;

  return (
    <div className="fade-in">
      <PageHeader
        title="My Services"
        subtitle={`${services.length} service listings`}
        actions={<Button onClick={() => router.push("/dashboard/seller/new-service")}>+ New Service</Button>}
      />

      <div className="mt-6">
        <DataTable
          columns={[
            { key: "title", header: "Service" },
            { key: "category", header: "Category" },
            { key: "base_price", header: "Price", align: "right", render: (v) => `$${Number(v).toLocaleString()}` },
            { key: "pricing_model", header: "Model" },
            { key: "is_active", header: "Status", render: (v) => <Badge variant={v ? "success" : "default"}>{v ? "Active" : "Inactive"}</Badge> },
          ]}
          rows={services}
          rowKey={(r) => r.id as string}
          disableMaxHeight
          emptyMessage="No services yet. Create your first listing."
        />
      </div>
    </div>
  );
}
