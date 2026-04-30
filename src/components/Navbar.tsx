import { Link, useNavigate, useLocation } from "react-router-dom";
import { toast } from "@/components/ui/use-toast";
import { Book, LogOut } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/hooks/useAuth";

export default function Navbar() {
  const location = useLocation();
  const navigate = useNavigate();
  const { isLoggedIn, logout } = useAuth();

  console.log("Navbar - isLoggedIn:", isLoggedIn);

  const handleLogout = () => {
    logout();
    toast({
      title: "Logged out",
      description: "You have been logged out of AeroPath Optimizer.",
    });
    navigate("/login");
  };

  return (
    <nav className="w-full bg-background border-b border-border px-4 py-2 flex items-center justify-between shadow-sm z-20">
      <Link
        to="/"
        className="text-xl font-extrabold tracking-tight flex items-center gap-2"
      >
        AeroPath Optimizer
      </Link>
      {isLoggedIn && (
        <div className="flex gap-2 items-center">
          <Button
            asChild
            size="sm"
            variant={location.pathname === "/my-bookings" ? "secondary" : "ghost"}
          >
            <Link to="/my-bookings" className="flex items-center gap-1">
              <Book className="w-4 h-4" />
              My Bookings
            </Link>
          </Button>
          <Button
            size="sm"
            variant="ghost"
            onClick={handleLogout}
            className="flex items-center gap-1"
          >
            <LogOut className="w-4 h-4" />
            Log out
          </Button>
        </div>
      )}
    </nav>
  );
}
