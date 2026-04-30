
import { Button } from "@/components/ui/button";
import { PlaneTakeoff } from "lucide-react";
import { useNavigate } from "react-router-dom";

const Index = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-blue-100 to-slate-100 dark:from-blue-950 dark:to-slate-900">
      <div className="bg-background rounded-xl shadow-2xl px-8 py-12 max-w-md w-full flex flex-col items-center animate-fade-in">
        <PlaneTakeoff className="text-blue-600 dark:text-blue-400 mb-4" size={48} />
        <h1 className="text-4xl font-bold mb-2 tracking-tight">AeroPath Optimizer</h1>
        <p className="text-lg text-muted-foreground mb-8 text-center">
          Welcome! The smart way to find and optimize your flight routes.
        </p>
        <div className="flex w-full flex-col gap-4">
          <Button className="w-full" size="lg" onClick={() => navigate("/create-account")}>
            Create Account
          </Button>
          <Button className="w-full" variant="secondary" size="lg" onClick={() => navigate("/login")}>
            Login
          </Button>
        </div>
      </div>
    </div>
  );
};

export default Index;

