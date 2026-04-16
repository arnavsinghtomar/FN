"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button, Input, Card, Alert, Stack, Container } from "@/ui-kit";
import { useAuth } from "@/stores/auth";
import dynamic from "next/dynamic";

const LoginScene = dynamic(() => import("@/components/Scene3D").then((m) => m.LoginScene), { ssr: false });

export default function LoginPage() {
  const router = useRouter();
  const login = useAuth((s) => s.login);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      const { user } = useAuth.getState();
      router.push(`/dashboard/${user?.role ?? "buyer"}`);
    } catch (err: unknown) {
      const axiosErr = err as { response?: { data?: { detail?: string | { msg: string }[] } } };
      const detail = axiosErr?.response?.data?.detail;
      const msg = typeof detail === "string" ? detail : Array.isArray(detail) ? detail.map((d) => d.msg).join(", ") : "Login failed. Check your credentials.";
      setError(msg);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center px-4 relative">
      <LoginScene />
      <Container maxWidth="sm" className="fade-in relative z-10">
        <Card className="p-2">
          <div className="px-6 pt-6 pb-2">
            <h1 className="heading-xl text-[var(--color-text)] text-center">Welcome Back</h1>
            <p className="caption text-center mt-1">Sign in to B2B Deal Negotiator</p>
          </div>

          <form onSubmit={handleSubmit} className="px-6 pb-6">
            <Stack gap="3">
              {error && <Alert variant="error" title={error} />}

              <Input
                label="Email"
                type="email"
                placeholder="you@company.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />

              <Input
                label="Password"
                type="password"
                placeholder="Enter your password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />

              <Button type="submit" loading={loading} className="w-full mt-2">
                Sign In
              </Button>

              <p className="caption text-center">
                Don&apos;t have an account?{" "}
                <a href="/register" className="text-[var(--color-primary)] font-medium hover:underline">
                  Register
                </a>
              </p>
            </Stack>
          </form>
        </Card>
      </Container>
    </div>
  );
}
