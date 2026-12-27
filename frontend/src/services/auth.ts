import api from "./api";

export interface User {
  id: number;
  username: string;
  email: string;
  role: "fan" | "admin";
}

interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface SignupData {
  username: string;
  email: string;
  password: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export const signup = async (data: SignupData) => {
  const response = await api.post<AuthResponse>(
    "/api/auth/signup",
    data
  );

  localStorage.setItem("access_token", response.data.access_token);
  return response.data.user;
};

export const login = async (data: LoginData) => {
  const response = await api.post<AuthResponse>(
    "/api/auth/login",
    data
  );

  localStorage.setItem("access_token", response.data.access_token);
  return response.data.user;
};

export const getCurrentUser = async () => {
  const response = await api.get<User>("/api/auth/me");
  return response.data;
};

export const logout = () => {
  localStorage.removeItem("access_token");
};
