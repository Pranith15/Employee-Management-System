import React, { createContext, useContext, useState, useEffect } from 'react';
import { api } from '../services/api';

const AuthContext = createContext(null);

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(() => {
    const saved = localStorage.getItem('ems_user');
    return saved ? JSON.parse(saved) : null;
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const initAuth = async () => {
      const token = api.getAccessToken();
      if (token) {
        try {
          const profile = await api.getMe();
          // Merge user and profile data
          const userData = {
            id: profile.id,
            email: profile.email,
            first_name: profile.first_name,
            last_name: profile.last_name,
            full_name: `${profile.first_name} ${profile.last_name}`,
            role: profile.role,
            is_staff: profile.role in ['ADMIN', 'HR'],
            ...(profile.profile || {}),
          };
          setUser(userData);
          localStorage.setItem('ems_user', JSON.stringify(userData));
        } catch (err) {
          console.error("Auth initialization error:", err);
          api.clearTokens();
          setUser(null);
        }
      }
      setLoading(false);
    };

    initAuth();
  }, []);

  const login = async (email, password, requiredRole = null) => {
    const data = await api.login(email, password);
    const loggedUser = data.user;

    if (requiredRole && loggedUser.role !== requiredRole && !(requiredRole === 'ADMIN' && loggedUser.role === 'HR')) {
      api.logout();
      setUser(null);
      throw new Error(`Unauthorized portal access. You cannot log in as ${requiredRole}.`);
    }

    setUser(loggedUser);
    return loggedUser;
  };

  const logout = () => {
    api.logout();
    setUser(null);
  };

  const refreshUser = async () => {
    try {
      const profile = await api.getMe();
      const userData = {
        id: profile.id,
        email: profile.email,
        first_name: profile.first_name,
        last_name: profile.last_name,
        full_name: `${profile.first_name} ${profile.last_name}`,
        role: profile.role,
        ...(profile.profile || {}),
      };
      setUser(userData);
      localStorage.setItem('ems_user', JSON.stringify(userData));
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <AuthContext.Provider value={{ user, loading, login, logout, refreshUser }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
