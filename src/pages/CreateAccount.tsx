import { useState } from "react";
import { useNavigate, Link } from "react-router-dom";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { toast } from "@/components/ui/use-toast";
import { useAuth } from "@/hooks/useAuth";
import { api } from "@/lib/api";

const CreateAccount = () => {
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
    confirmPassword: "",
    full_name: "",
  });
  const [errors, setErrors] = useState<{ [k: string]: string }>({});
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();
  const { login } = useAuth();

  const validate = () => {
    const errs: { [k: string]: string } = {};
    if (!form.username.trim()) errs.username = "Username is required";
    if (!form.email.trim()) errs.email = "Email is required";
    else if (!/\S+@\S+\.\S+/.test(form.email)) errs.email = "Invalid email";
    if (!form.password) errs.password = "Password is required";
    else if (form.password.length < 6) errs.password = "Password too short";
    if (!form.confirmPassword) errs.confirmPassword = "Confirm password is required";
    else if (form.password && form.confirmPassword !== form.password)
      errs.confirmPassword = "Passwords do not match";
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
      const data = await api<{ token: string }>('/register', {
        method: 'POST',
        body: JSON.stringify(form),
        requiresAuth: false
      });
      
      console.log("Login successful in CreateAccount.tsx, calling login()");
      login(data.token);
      console.log("isLoggedIn status in localStorage after login():", localStorage.getItem("is_logged_in"));
      toast({
        title: "Account created!",
        description: "Welcome aboard. Let's search for a flight!",
      });
      navigate("/search-flights");
    } catch (error) {
      toast({
        title: "Registration failed",
        description: error instanceof Error ? error.message : "An error occurred during registration.",
        variant: "destructive",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-100 to-slate-100 dark:from-blue-950 dark:to-slate-900">
      <form
        className="bg-background rounded-xl shadow-2xl px-8 py-10 max-w-md w-full flex flex-col gap-6 animate-fade-in"
        onSubmit={handleSubmit}
        autoComplete="off"
      >
        <h2 className="text-3xl font-bold text-center mb-0">Create Account</h2>
        <div>
          <Label htmlFor="username">Username</Label>
          <Input
            id="username"
            name="username"
            autoComplete="username"
            value={form.username}
            onChange={handleChange}
            disabled={loading}
            className={`mt-1 ${errors.username ? "border-destructive" : ""}`}
          />
          {errors.username && (
            <span className="text-destructive text-xs">{errors.username}</span>
          )}
        </div>
        <div>
          <Label htmlFor="email">Email</Label>
          <Input
            id="email"
            name="email"
            type="email"
            autoComplete="email"
            value={form.email}
            onChange={handleChange}
            disabled={loading}
            className={`mt-1 ${errors.email ? "border-destructive" : ""}`}
          />
          {errors.email && (
            <span className="text-destructive text-xs">{errors.email}</span>
          )}
        </div>
        <div>
          <Label htmlFor="full_name">Full Name</Label>
          <Input
            id="full_name"
            name="full_name"
            autoComplete="name"
            value={form.full_name}
            onChange={handleChange}
            disabled={loading}
          />
        </div>
        <div>
          <Label htmlFor="password">Password</Label>
          <Input
            id="password"
            name="password"
            type="password"
            autoComplete="new-password"
            value={form.password}
            onChange={handleChange}
            disabled={loading}
            className={`mt-1 ${errors.password ? "border-destructive" : ""}`}
          />
          {errors.password && (
            <span className="text-destructive text-xs">{errors.password}</span>
          )}
        </div>
        <div>
          <Label htmlFor="confirmPassword">Confirm Password</Label>
          <Input
            id="confirmPassword"
            name="confirmPassword"
            type="password"
            autoComplete="new-password"
            value={form.confirmPassword}
            onChange={handleChange}
            disabled={loading}
            className={`mt-1 ${errors.confirmPassword ? "border-destructive" : ""}`}
          />
          {errors.confirmPassword && (
            <span className="text-destructive text-xs">{errors.confirmPassword}</span>
          )}
        </div>
        <Button
          type="submit"
          className="w-full mt-2"
          size="lg"
          disabled={loading}
        >
          {loading ? "Creating..." : "Create Account"}
        </Button>
        <p className="text-sm text-center mt-1 text-muted-foreground">
          Already have an account?{" "}
          <Link
            to="/login"
            className="underline hover:text-primary font-medium"
          >
            Login
          </Link>
        </p>
      </form>
    </div>
  );
};
export default CreateAccount;
