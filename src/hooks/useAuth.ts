import { useState, useEffect, useCallback } from "react";

const AUTH_KEY = "is_logged_in";
const TOKEN_KEY = "auth_token";

export function useAuth() {
  const [isLoggedIn, setIsLoggedIn] = useState(() => {
    return !!localStorage.getItem(TOKEN_KEY);
  });

  useEffect(() => {
    localStorage.setItem(AUTH_KEY, isLoggedIn ? "true" : "false");
  }, [isLoggedIn]);

  const login = useCallback((token: string) => {
    localStorage.setItem(TOKEN_KEY, token);
    setIsLoggedIn(true);
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setIsLoggedIn(false);
  }, []);

  const getToken = useCallback(() => {
    return localStorage.getItem(TOKEN_KEY);
  }, []);

  return { isLoggedIn, login, logout, getToken };
} 