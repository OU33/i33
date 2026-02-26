"use client";

import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/lib/auth-context";

type Values = { email: string; password: string };

export default function LoginPage() {
  const { register, handleSubmit, formState } = useForm<Values>();
  const { login } = useAuth();
  const { toast } = useToast();
  const router = useRouter();

  return (
    <div className="mx-auto flex min-h-screen max-w-md items-center px-4">
      <Card className="w-full space-y-4">
        <h1 className="text-2xl font-bold">Iniciar sesión</h1>
        <form
          className="space-y-3"
          onSubmit={handleSubmit(async (values) => {
            try {
              await login(values.email, values.password);
              toast({ title: "Bienvenido" });
              router.push("/dashboard");
            } catch (error: any) {
              toast({ title: "Error de login", description: error?.response?.data?.detail ?? "Error", variant: "destructive" });
            }
          })}
        >
          <div className="space-y-1">
            <Label htmlFor="email">Email</Label>
            <Input id="email" type="email" {...register("email", { required: true })} />
          </div>
          <div className="space-y-1">
            <Label htmlFor="password">Password</Label>
            <Input id="password" type="password" {...register("password", { required: true })} />
          </div>
          <Button disabled={formState.isSubmitting} className="w-full">
            Entrar
          </Button>
        </form>
        <p className="text-sm text-slate-600">
          ¿No tienes cuenta? <a href="/register" className="underline">Regístrate</a>
        </p>
      </Card>
    </div>
  );
}
