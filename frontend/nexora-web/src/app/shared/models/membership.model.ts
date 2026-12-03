/**
 * Modelos de Membresías
 * FASE 4 - Frontend Angular
 */

export interface Membership {
  membership_id: string;
  user_id: string;
  organization_id: string;
  condominium_id: string;
  role: MembershipRole;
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
  GUEST = 'GUEST'
}

export interface CreateMembershipRequest {
  user_id: string;
  condominium_id: string;
  role: MembershipRole;
  apartment_number?: string;
  phone?: string;
}

export interface UpdateMembershipRequest {
  role?: MembershipRole;
  apartment_number?: string;
  phone?: string;
  is_active?: boolean;
}

export interface MembershipResponse {
  data: Membership;
  message: string;
  timestamp: string;
}

export interface MembershipsListResponse {
  data: Membership[];
  pagination: Pagination;
  message: string;
  timestamp: string;
}

export interface Pagination {
  skip: number;
  limit: number;
  total: number;
  pages: number;
}
