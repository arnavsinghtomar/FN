"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { useAuth } from "@/stores/auth";
import { Spinner } from "@/ui-kit";

export default function HomePage() {
  const router = useRouter();
  const { user, loading, loadUser } = useAuth();

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  useEffect(() => {
    if (!loading) {
      if (user) {
        router.replace(`/dashboard/${user.role}`);
      } else {
        router.replace("/login");
      }
    }
  }, [loading, user, router]);

  return (
    <div className="min-h-screen flex items-center justify-center">
      <Spinner size="lg" />
    </div>
  );
}
