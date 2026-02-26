"use client";

import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";

import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useToast } from "@/hooks/use-toast";
import { useAuth } from "@/lib/auth-context";

type Values = { fullName: string; email: string; password: string };

export default function RegisterPage() {
  const { register, handleSubmit, formState } = useForm<Values>();
  const { register: registerUser } = useAuth();
  const { toast } = useToast();
  const router = useRouter();

  return (
    <div className="mx-auto flex min-h-screen max-w-md items-center px-4">
      <Card className="w-full space-y-4">
        <h1 className="text-2xl font-bold">Crear cuenta</h1>
        <form
          className="space-y-3"
          onSubmit={handleSubmit(async (values) => {
            try {
              await registerUser(values.fullName, values.email, values.password);
              toast({ title: "Cuenta creada" });
              router.push("/dashboard");
            } catch (error: any) {
              toast({ title: "Error de registro", description: error?.response?.data?.detail ?? "Error", variant: "destructive" });
            }
          })}
        >
          <div className="space-y-1">
            <Label htmlFor="fullName">Nombre completo</Label>
            <Input id="fullName" {...register("fullName", { required: true, minLength: 2 })} />
          </div>
          <div className="space-y-1">
            <Label htmlFor="email">Email</Label>
            <Input id="email" type="email" {...register("email", { required: true })} />
          </div>
          <div className="space-y-1">
            <Label htmlFor="password">Password</Label>
            <Input id="password" type="password" {...register("password", { required: true, minLength: 8 })} />
          </div>
          <Button disabled={formState.isSubmitting} className="w-full">
            Registrarme
          </Button>
        </form>
      </Card>
    </div>
  );
}
