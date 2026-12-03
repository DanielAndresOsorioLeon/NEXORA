/**
 * Modelos de Conjuntos (Condominios)
 * FASE 4 - Frontend Angular
 */

export interface Condominium {
  condominium_id: string;
  organization_id: string;
  name: string;
  address: string;
  city: string;
  country: string;
  total_buildings: number;
  total_units: number;
  phone: string;
  email: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateCondominiumRequest {
  name: string;
  address: string;
  city: string;
  country: string;
  total_buildings: number;
  total_units: number;
  phone: string;
  email: string;
}

export interface UpdateCondominiumRequest {
  name?: string;
  address?: string;
  city?: string;
  country?: string;
  total_buildings?: number;
  total_units?: number;
  phone?: string;
  email?: string;
}

export interface CondominiumResponse {
  data: Condominium;
  message: string;
  timestamp: string;
}

export interface CondominiumsListResponse {
  data: Condominium[];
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
