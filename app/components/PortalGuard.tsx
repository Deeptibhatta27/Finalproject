"use client";

import React, { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '../contexts/AuthContext';

interface PortalGuardProps {
  children: React.ReactNode;
  portalType: 'investor' | 'startup';
  fallback?: React.ReactNode;
}

const PortalGuard: React.FC<PortalGuardProps> = ({ 
  children, 
  portalType, 
  fallback = <div>Loading...</div> 
}) => {
  const { user, loading, validateAccess } = useAuth();
  const router = useRouter();

  useEffect(() => {
    if (!loading) {
      if (!user) {
        // User not authenticated, redirect to login
        router.push('/login');
        return;
      }

      if (!validateAccess(portalType)) {
        // User doesn't have access to this portal, redirect to appropriate dashboard
        if (user.role === 'investor') {
          router.push('/investor/dashboard');
        } else if (user.role === 'startup') {
          router.push('/startup/dashboard');
        } else {
          router.push('/');
        }
        return;
      }
    }
  }, [user, loading, portalType, router, validateAccess]);

  // Show loading while checking authentication
  if (loading) {
    return <>{fallback}</>;
  }

  // Show access denied if user is authenticated but doesn't have access
  if (user && !validateAccess(portalType)) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <div className="max-w-md w-full bg-white shadow-lg rounded-lg p-6 text-center">
          <div className="text-red-500 text-6xl mb-4">🚫</div>
          <h2 className="text-2xl font-bold text-gray-800 mb-2">Access Denied</h2>
          <p className="text-gray-600 mb-4">
            You don't have permission to access the {portalType} portal.
          </p>
          <p className="text-sm text-gray-500">
            Redirecting to your dashboard...
          </p>
        </div>
      </div>
    );
  }

  // Show children if user is authenticated and has access
  if (user && validateAccess(portalType)) {
    return <>{children}</>;
  }

  // Show loading while redirecting
  return <>{fallback}</>;
};

export default PortalGuard;
