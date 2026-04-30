import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { toast } from "@/components/ui/use-toast";
import { LogIn } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/lib/api";

const Login = () => {
  const [form, setForm] = useState({ identifier: "", password: "" });
  const [errors, setErrors] = useState<{ [k: string]: string }>({});
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuth();

  const validate = () => {
    const errs: { [k: string]: string } = {};
    if (!form.identifier.trim()) errs.identifier = "Username or Email is required";
    if (!form.password) errs.password = "Password is required";
    setErrors(errs);
    return Object.keys(errs).length === 0;
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setForm({ ...form, [e.target.name]: e.target.value });
    setErrors({ ...errors, [e.target.name]: "" });
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validate()) return;
    setLoading(true);
    try {
      const data = await api<{ token: string }>('/login', {
        method: 'POST',
        body: JSON.stringify(form),
        requiresAuth: false
      });
      
      login(data.token);
      toast({
        title: "Login successful!",
        description: "Welcome back!",
      });
      navigate("/search-flights");
    } catch (error) {
      toast({
        title: "Login failed",
        description: error instanceof Error ? error.message : "Invalid username or password",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-100 to-slate-100 dark:from-blue-950 dark:to-slate-900">
      <form className="bg-background rounded-xl shadow-2xl px-8 py-10 max-w-md w-full flex flex-col gap-6 animate-fade-in"
        onSubmit={handleSubmit}
        autoComplete="off"
      >
        <div className="flex items-center gap-2 justify-center mb-2">
          <LogIn className="text-blue-600 dark:text-blue-400" size={30} />
          <h2 className="text-3xl font-bold text-center mb-0">Login</h2>
        </div>
        <div>
          <Label htmlFor="identifier">Username or Email</Label>
          <Input
            id="identifier"
            name="identifier"
            type="text"
            autoComplete="username"
            value={form.identifier}
            onChange={handleChange}
            disabled={loading}
            className={`mt-1 ${errors.identifier ? "border-destructive" : ""}`}
          />
          {errors.identifier && (
            <span className="text-destructive text-xs">{errors.identifier}</span>
          )}
        </div>
        <div>
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            name="password"
            type="password"
            autoComplete="current-password"
            value={form.password}
            onChange={handleChange}
            disabled={loading}
            className={`mt-1 ${errors.password ? "border-destructive" : ""}`}
          />
          {errors.password && (
            <span className="text-destructive text-xs">{errors.password}</span>
          )}
        </div>
        <Button type="submit" className="w-full mt-2" size="lg" disabled={loading}>
          {loading ? "Logging in..." : "Login"}
        </Button>
        <p className="text-sm text-center mt-1 text-muted-foreground">
          Don&#39;t have an account?{" "}
          <Link to="/create-account" className="underline hover:text-primary font-medium">
            Create Account
          </Link>
        </p>
      </form>
    </div>
  );
};
export default Login;

