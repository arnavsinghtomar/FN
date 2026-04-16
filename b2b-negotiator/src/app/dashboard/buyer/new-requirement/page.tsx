"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button, Input, Textarea, Card, Alert, Badge, Stack, Grid, Spinner, PageHeader } from "@/ui-kit";
import api from "@/lib/api";

interface Extracted {
  category?: string;
  subcategory?: string;
  budget_min?: number;
  budget_max?: number;
  currency?: string;
  timeline_days?: number;
  geographic_constraint?: string;
  quality_expectations?: string;
  compliance_requirements?: string[];
  scale_description?: string;
  priority?: string;
}

interface ExtractionResult {
  extracted: Extracted;
  confidence_scores: Record<string, number>;
  clarifying_questions: string[];
}

type Step = "chat" | "review" | "submitted";

export default function NewRequirementPage() {
  const router = useRouter();
  const [step, setStep] = useState<Step>("chat");
  const [rawText, setRawText] = useState("");
  const [extracting, setExtracting] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<ExtractionResult | null>(null);
  const [edited, setEdited] = useState<Extracted>({});
  const [requirementId, setRequirementId] = useState("");

  async function handleExtract() {
    if (rawText.length < 20) {
      setError("Please describe your requirement in at least 20 characters");
      return;
    }
    setError("");
    setExtracting(true);
    try {
      const { data } = await api.post("/requirements/extract", { raw_text: rawText });
      setResult(data);
      setEdited(data.extracted);
      setStep("review");
    } catch {
      setError("AI extraction failed. Please try again.");
    } finally {
      setExtracting(false);
    }
  }

  async function handleSubmit() {
    setSubmitting(true);
    setError("");
    try {
      const { data } = await api.post("/requirements", {
        raw_text: rawText,
        ...edited,
      });
      setRequirementId(data.id);
      setStep("submitted");
    } catch {
      setError("Failed to submit requirement");
    } finally {
      setSubmitting(false);
    }
  }

  function updateField(field: string, value: unknown) {
    setEdited((prev) => ({ ...prev, [field]: value }));
  }

  function confidenceColor(score: number) {
    if (score >= 0.85) return "success";
    if (score >= 0.7) return "warning";
    return "danger";
  }

  return (
    <div className="fade-in">
      <PageHeader
        title="New Requirement"
        subtitle="Describe what you need — AI will extract structured details"
      />

      {/* Step 1: Chat */}
      {step === "chat" && (
        <Card className="mt-6 p-0">
          <div className="p-6 border-b border-[var(--color-border)]">
            <div className="flex items-start gap-3 mb-4">
              <div className="w-8 h-8 rounded-full bg-[var(--color-primary)] flex items-center justify-center text-[var(--color-button-text)] body-sm font-bold shrink-0">
                AI
              </div>
              <div className="glass-subtle rounded-[var(--radius-md)] p-4 flex-1">
                <p className="body-sm">
                  Hello! Tell me about the B2B service you&apos;re looking for. Describe your needs
                  in as much detail as possible — budget, timeline, region, certifications, scope.
                </p>
              </div>
            </div>
          </div>

          <div className="p-6">
            <Stack gap="3">
              {error && <Alert variant="error" title={error} />}

              <Textarea
                label="Your requirement"
                placeholder="e.g. I need a cloud migration service for 200 VMs, budget around $50k, must be done in 3 months, provider in North America, SOC2 certified..."
                rows={5}
                value={rawText}
                onChange={(e) => setRawText(e.target.value)}
              />

              <Button onClick={handleExtract} loading={extracting} className="w-full">
                {extracting ? "AI is analyzing..." : "Extract with AI"}
              </Button>
            </Stack>
          </div>
        </Card>
      )}

      {/* Step 2: Review extracted fields */}
      {step === "review" && result && (
        <Stack gap="4" className="mt-6">
          {/* AI response bubble */}
          <div className="flex items-start gap-3">
            <div className="w-8 h-8 rounded-full bg-[var(--color-primary)] flex items-center justify-center text-[var(--color-button-text)] body-sm font-bold shrink-0">
              AI
            </div>
            <div className="glass-subtle rounded-[var(--radius-md)] p-4 flex-1">
              <p className="body-sm">
                I&apos;ve extracted the following fields. Review and edit anything that looks off,
                then submit to find matching vendors.
              </p>
            </div>
          </div>

          {/* Clarifying questions */}
          {result.clarifying_questions.length > 0 && (
            <Alert
              variant="warning"
              title="Clarifying Questions"
              description={result.clarifying_questions.join(" · ")}
            />
          )}

          {/* Editable fields */}
          <Card title="Extracted Fields">
            <Grid cols={1} colsMd={2} gap="3">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="body-sm font-medium">Category</span>
                  <Badge variant={confidenceColor(result.confidence_scores.category ?? 0)} className="text-[10px]">
                    {((result.confidence_scores.category ?? 0) * 100).toFixed(0)}%
                  </Badge>
                </div>
                <Input
                  value={edited.category ?? ""}
                  onChange={(e) => updateField("category", e.target.value)}
                />
              </div>

              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="body-sm font-medium">Subcategory</span>
                  <Badge variant={confidenceColor(result.confidence_scores.subcategory ?? 0)} className="text-[10px]">
                    {((result.confidence_scores.subcategory ?? 0) * 100).toFixed(0)}%
                  </Badge>
                </div>
                <Input
                  value={edited.subcategory ?? ""}
                  onChange={(e) => updateField("subcategory", e.target.value)}
                />
              </div>

              <Input
                label="Budget Min ($)"
                type="number"
                value={edited.budget_min ?? ""}
                onChange={(e) => updateField("budget_min", e.target.value ? Number(e.target.value) : null)}
              />

              <Input
                label="Budget Max ($)"
                type="number"
                value={edited.budget_max ?? ""}
                onChange={(e) => updateField("budget_max", e.target.value ? Number(e.target.value) : null)}
              />

              <Input
                label="Timeline (days)"
                type="number"
                value={edited.timeline_days ?? ""}
                onChange={(e) => updateField("timeline_days", e.target.value ? Number(e.target.value) : null)}
              />

              <Input
                label="Region"
                value={edited.geographic_constraint ?? ""}
                onChange={(e) => updateField("geographic_constraint", e.target.value)}
              />

              <Input
                label="Priority"
                value={edited.priority ?? "medium"}
                onChange={(e) => updateField("priority", e.target.value)}
              />

              <Input
                label="Scale"
                value={edited.scale_description ?? ""}
                onChange={(e) => updateField("scale_description", e.target.value)}
              />
            </Grid>

            {error && <Alert variant="error" title={error} className="mt-4" />}

            <div className="flex gap-2 mt-6">
              <Button variant="secondary" onClick={() => setStep("chat")}>
                Back
              </Button>
              <Button onClick={handleSubmit} loading={submitting} className="flex-1">
                Submit & Find Matches
              </Button>
            </div>
          </Card>
        </Stack>
      )}

      {/* Step 3: Submitted */}
      {step === "submitted" && (
        <Card className="mt-6">
          <Stack gap="3" align="center" className="py-8">
            <div className="w-16 h-16 rounded-full bg-[color-mix(in_srgb,var(--color-success)_15%,transparent)] flex items-center justify-center">
              <svg className="w-8 h-8 text-[var(--color-success)]" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
              </svg>
            </div>
            <h2 className="heading-lg text-[var(--color-text)]">Requirement Submitted!</h2>
            <p className="body-sm text-center max-w-md">
              Your requirement has been submitted. Click below to see matching vendor services.
            </p>
            <Button onClick={() => router.push(`/dashboard/buyer/matches?req=${requirementId}`)}>
              View Matches
            </Button>
          </Stack>
        </Card>
      )}
    </div>
  );
}
