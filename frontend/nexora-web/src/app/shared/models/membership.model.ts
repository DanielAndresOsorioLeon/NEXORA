/**
 * Modelos de Membresías
 * FASE 4 - Frontend Angular
 */

export interface Membership {
  id: string;
  membership_id?: string;
  user_id: string;
  name: string;
  email: string;
  organization_id: string;
  condominium_id: string;
  condominium_name?: string;
  role: string;
  apartment_number?: string;
  phone?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export enum MembershipRole {
  ADMIN = 'ADMIN',
  MANAGER = 'MANAGER',
  OWNER = 'OWNER',
  RESIDENT = 'RESIDENT',
  STAFF = 'STAFF',
  GUEST = 'GUEST'
}

export interface CreateMembershipRequest {
  name: string;
  email: string;
  phone: string;
  condominium_id: string;
  role: string;
  user_id?: string;
  apartment_number?: string;
  is_active?: boolean;
}

export interface UpdateMembershipRequest {
  name?: string;
  email?: string;
  phone?: string;
  role?: string;
  apartment_number?: string;
  is_active?: boolean;
}

export interface MembershipResponse {
  data: Membership;
  message: string;
  timestamp: string;
}

export interface MembershipsListResponse {
  data: Membership[];
  total: number;
  skip: number;
  limit: number;
  message: string;
  timestamp: string;
}
