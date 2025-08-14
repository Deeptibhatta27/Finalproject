"use client";

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { useRouter } from 'next/navigation';
import { decodeJWTToken, isTokenValid } from '../utils/auth';
import { getRedirectUrl, validatePortalAccess } from '../config/api';

interface User {
  id: string;
  username: string;
  email: string;
  role: 'investor' | 'startup' | 'admin';
}

interface AuthContextType {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
  register: (userData: any, role: 'investor' | 'startup') => Promise<boolean>;
  validateAccess: (portalType: 'investor' | 'startup') => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const router = useRouter();

  // Check if user is authenticated on app load
  useEffect(() => {
    const checkAuth = () => {
      const token = localStorage.getItem('authToken');
      if (token && isTokenValid(token)) {
        const payload = decodeJWTToken(token);
        if (payload) {
          setUser({
            id: payload.user_id || payload.userId,
            username: payload.username,
            email: payload.email || payload.username,
            role: payload.role,
          });
        }
      }
      setLoading(false);
    };

    checkAuth();
  }, []);

  const login = async (email: string, password: string): Promise<boolean> => {
    try {
      const response = await fetch('http://localhost:8000/api/accounts/login/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ username: email, password }),
      });

      const data = await response.json();

      if (response.ok && data.access) {
        localStorage.setItem('authToken', data.access);
        const payload = decodeJWTToken(data.access);
        if (payload) {
          const userData = {
            id: payload.user_id || payload.userId,
            username: payload.username,
            email: payload.email || payload.username,
            role: payload.role,
          };
          setUser(userData);
          
          // Redirect based on role
          const redirectUrl = getRedirectUrl(userData.role);
          router.push(redirectUrl);
        }
        return true;
      }
      return false;
    } catch (error) {
      console.error('Login error:', error);
      return false;
    }
  };

  const logout = () => {
    localStorage.removeItem('authToken');
    setUser(null);
    router.push('/login');
  };

  const register = async (userData: any, role: 'investor' | 'startup'): Promise<boolean> => {
    try {
      const endpoint = role === 'investor' 
        ? 'http://localhost:8000/api/accounts/register/investor/'
        : 'http://localhost:8000/api/accounts/register/startup/';

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      });

      const data = await response.json();

      if (response.ok) {
        // Registration successful, redirect to login
        router.push('/login');
        return true;
      }
      return false;
    } catch (error) {
      console.error('Registration error:', error);
      return false;
    }
  };

  const validateAccess = (portalType: 'investor' | 'startup'): boolean => {
    if (!user) return false;
    return validatePortalAccess(user.role, portalType);
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, register, validateAccess }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}; 