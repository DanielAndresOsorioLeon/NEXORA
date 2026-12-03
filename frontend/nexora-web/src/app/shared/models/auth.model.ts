/**
 * Modelos de Autenticación
 * FASE 4 - Frontend Angular
 */

export interface JwtToken {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface User {
  user_id: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  organizations: string[];
  condominiums: string[];
}

export enum UserRole {
  SUPER_ADMIN = 'SUPER_ADMIN',
  COMPANY_ADMIN = 'COMPANY_ADMIN',
  RESIDENT = 'RESIDENT'
}

export interface AuthCredentials {
  email: string;
  password: string;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
  user: User;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}
