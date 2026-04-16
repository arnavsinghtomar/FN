"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button, Input, Select, Card, Alert, Stack, Container } from "@/ui-kit";
import { useAuth } from "@/stores/auth";
import dynamic from "next/dynamic";

const LoginScene = dynamic(() => import("@/components/Scene3D").then((m) => m.LoginScene), { ssr: false });

const industryOptions = [
  { value: "Technology", label: "Technology" },
  { value: "Cloud Services", label: "Cloud Services" },
  { value: "IT Consulting", label: "IT Consulting" },
  { value: "Marketing", label: "Marketing" },
  { value: "Finance", label: "Finance" },
  { value: "Healthcare", label: "Healthcare" },
  { value: "Manufacturing", label: "Manufacturing" },
  { value: "Other", label: "Other" },
];

const roleOptions = [
  { value: "buyer", label: "Buyer — I need services" },
  { value: "seller", label: "Seller — I provide services" },
];

export default function RegisterPage() {
  const router = useRouter();
  const register = useAuth((s) => s.register);
  const [form, setForm] = useState({
    name: "",
    email: "",
    company_name: "",
    industry: "Technology",
    role: "buyer",
    password: "",
    confirmPassword: "",
  });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  function update(field: string, value: string) {
    setForm((prev) => ({ ...prev, [field]: value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");

    if (form.password !== form.confirmPassword) {
      setError("Passwords do not match");
      return;
    }
    if (form.password.length < 8) {
      setError("Password must be at least 8 characters");
      return;
    }

    setLoading(true);
    try {
      await register({
        name: form.name,
        email: form.email,
        password: form.password,
        company_name: form.company_name,
        industry: form.industry,
        role: form.role as "buyer" | "seller",
      });
      router.push("/login");
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string | { msg: string }[] } } };
      const detail = axiosErr?.response?.data?.detail;
      const msg = typeof detail === "string" ? detail : Array.isArray(detail) ? detail.map((d) => d.msg).join(", ") : "Registration failed. Check all fields and try again.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4 py-12 relative">
      <LoginScene />
      <Container maxWidth="sm" className="fade-in relative z-10">
        <Card className="p-2">
          <div className="px-6 pt-6 pb-2">
            <h1 className="heading-xl text-[var(--color-text)] text-center">Create Account</h1>
            <p className="caption text-center mt-1">Join the B2B Deal Negotiator marketplace</p>
          </div>

          <form onSubmit={handleSubmit} className="px-6 pb-6">
            <Stack gap="3">
              {error && <Alert variant="error" title={error} />}

              <Select
                label="I am a"
                options={roleOptions}
                value={form.role}
                onChange={(e) => update("role", e.target.value)}
              />

              <Input
                label="Full Name"
                placeholder="John Doe"
                value={form.name}
                onChange={(e) => update("name", e.target.value)}
                required
              />

              <Input
                label="Email"
                type="email"
                placeholder="you@company.com"
                value={form.email}
                onChange={(e) => update("email", e.target.value)}
                required
              />

              <Input
                label="Company Name"
                placeholder="Acme Corp"
                value={form.company_name}
                onChange={(e) => update("company_name", e.target.value)}
                required
              />

              <Select
                label="Industry"
                options={industryOptions}
                value={form.industry}
                onChange={(e) => update("industry", e.target.value)}
              />

              <Input
                label="Password"
                type="password"
                placeholder="Min 8 characters"
                value={form.password}
                onChange={(e) => update("password", e.target.value)}
                required
              />

              <Input
                label="Confirm Password"
                type="password"
                placeholder="Re-enter password"
                value={form.confirmPassword}
                onChange={(e) => update("confirmPassword", e.target.value)}
                required
              />

              <Button type="submit" loading={loading} className="w-full mt-2">
                Create Account
              </Button>

              <p className="caption text-center">
                Already have an account?{" "}
                <a href="/login" className="text-[var(--color-primary)] font-medium hover:underline">
                  Sign in
                </a>
              </p>
            </Stack>
          </form>
        </Card>
      </Container>
    </div>
  );
}
