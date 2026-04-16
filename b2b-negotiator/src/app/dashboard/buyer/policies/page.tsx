"use client";

import { useEffect, useState } from "react";
import { Card, Badge, Button, Stack, Grid, Spinner, PageHeader, Alert, Select, Input, Textarea } from "@/ui-kit";
import api from "@/lib/api";

interface PolicyDoc {
  id: string;
  title: string;
  doc_type: string;
  file_size: number;
  description: string | null;
  created_at: string;
}

const docTypeOptions = [
  { value: "liability", label: "Liability Policy" },
  { value: "termination", label: "Termination Policy" },
  { value: "privacy", label: "Privacy Policy" },
  { value: "nda", label: "NDA" },
  { value: "sla", label: "SLA" },
  { value: "other", label: "Other" },
];

const docTypeVariant: Record<string, "default" | "success" | "info" | "warning" | "danger"> = {
  liability: "danger", termination: "warning", privacy: "info",
  nda: "success", sla: "info", other: "default",
};

export default function PoliciesPage() {
  const [policies, setPolicies] = useState<PolicyDoc[]>([]);
  const [loading, setLoading] = useState(true);
  const [showUpload, setShowUpload] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({ title: "", doc_type: "liability", description: "" });
  const [file, setFile] = useState<File | null>(null);

  async function load() {
    try {
      const { data } = await api.get("/policies");
      setPolicies(data);
    } catch {} finally { setLoading(false); }
  }

  useEffect(() => { load(); }, []);

  async function handleUpload(e: React.FormEvent) {
    e.preventDefault();
    if (!file) { setMessage("Please select a file"); return; }
    setUploading(true);
    setMessage("");
    try {
      const fd = new FormData();
      fd.append("title", form.title);
      fd.append("doc_type", form.doc_type);
      fd.append("description", form.description);
      fd.append("file", file);
      await api.post("/policies", fd, { headers: { "Content-Type": "multipart/form-data" } });
      setShowUpload(false);
      setForm({ title: "", doc_type: "liability", description: "" });
      setFile(null);
      setMessage("Policy uploaded successfully");
      load();
    } catch {
      setMessage("Upload failed");
    } finally { setUploading(false); }
  }

  async function handleDownload(id: string, title: string) {
    try {
      const response = await api.get(`/policies/${id}/download`, { responseType: "blob" });
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const a = document.createElement("a");
      a.href = url;
      a.download = `${title}.pdf`;
      a.click();
      window.URL.revokeObjectURL(url);
    } catch { setMessage("Download failed"); }
  }

  async function handleDelete(id: string) {
    if (!confirm("Delete this policy document?")) return;
    try {
      await api.delete(`/policies/${id}`);
      load();
    } catch { setMessage("Delete failed"); }
  }

  function formatSize(bytes: number) {
    if (bytes < 1024) return `${bytes} B`;
    return `${(bytes / 1024).toFixed(1)} KB`;
  }

  if (loading) return <div className="flex justify-center py-20"><Spinner size="lg" /></div>;

  return (
    <div className="fade-in">
      <PageHeader
        title="Policy Documents"
        subtitle="Upload and manage your company policies, NDAs, and SLAs"
        actions={<Button onClick={() => setShowUpload(!showUpload)}>+ Upload Policy</Button>}
      />

      {message && <Alert variant={message.includes("success") ? "success" : "error"} title={message} className="mt-4" onDismiss={() => setMessage("")} />}

      {/* Upload form */}
      {showUpload && (
        <Card title="Upload New Policy Document" className="mt-4">
          <form onSubmit={handleUpload}>
            <Stack gap="3">
              <Grid cols={1} colsMd={2} gap="3">
                <Input label="Document Title" placeholder="e.g. Standard Liability Policy" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
                <Select label="Document Type" options={docTypeOptions} value={form.doc_type} onChange={(e) => setForm({ ...form, doc_type: e.target.value })} />
              </Grid>
              <Textarea label="Description (optional)" placeholder="Brief description of this policy..." rows={2} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
              <div>
                <label className="body-sm font-medium text-[var(--color-text)] block mb-1">File (PDF)</label>
                <input
                  type="file"
                  accept=".pdf"
                  onChange={(e) => setFile(e.target.files?.[0] ?? null)}
                  className="body-sm text-[var(--color-text)]"
                />
              </div>
              <div className="flex gap-2">
                <Button type="submit" loading={uploading}>Upload</Button>
                <Button variant="ghost" type="button" onClick={() => setShowUpload(false)}>Cancel</Button>
              </div>
            </Stack>
          </form>
        </Card>
      )}

      {/* Policy list */}
      {policies.length === 0 ? (
        <Card className="mt-6">
          <Stack gap="2" align="center" className="py-8">
            <p className="body-sm">No policy documents uploaded yet.</p>
            <p className="caption">Upload your liability, termination, privacy, NDA, or SLA documents to use in proposals.</p>
          </Stack>
        </Card>
      ) : (
        <Stack gap="2" className="mt-6 stagger-in">
          {policies.map((doc) => (
            <Card key={doc.id}>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-[var(--radius-sm)] bg-[color-mix(in_srgb,var(--color-primary)_10%,transparent)] flex items-center justify-center">
                    <svg className="w-5 h-5 text-[var(--color-primary)]" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8">
                      <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
                    </svg>
                  </div>
                  <div>
                    <p className="body-sm font-medium text-[var(--color-text)]">{doc.title}</p>
                    <p className="caption">{formatSize(doc.file_size)} · {new Date(doc.created_at).toLocaleDateString()}</p>
                  </div>
                  <Badge variant={docTypeVariant[doc.doc_type] ?? "default"}>{doc.doc_type.toUpperCase()}</Badge>
                </div>
                <div className="flex gap-2">
                  <Button variant="secondary" size="sm" onClick={() => handleDownload(doc.id, doc.title)}>Download</Button>
                  <Button variant="danger" size="sm" onClick={() => handleDelete(doc.id)}>Delete</Button>
                </div>
              </div>
            </Card>
          ))}
        </Stack>
      )}
    </div>
  );
}
