/**
 * Modelos de Conjuntos (Condominios)
 * FASE 4 - Frontend Angular
 */

export interface Condominium {
  id: string;
  condominium_id?: string;
  organization_id: string;
  name: string;
  address: string;
  city: string;
  state: string;
  postal_code: string;
  country?: string;
  total_buildings?: number;
  total_units: number;
  condominium_type: string;
  phone?: string;
  email?: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export interface CreateCondominiumRequest {
  name: string;
  address: string;
  city: string;
  state: string;
  postal_code: string;
  total_units: number;
  condominium_type: string;
  organization_id?: string;
  phone?: string;
  email?: string;
}

export interface UpdateCondominiumRequest {
  name?: string;
  address?: string;
  city?: string;
  state?: string;
  postal_code?: string;
  total_units?: number;
  condominium_type?: string;
  phone?: string;
  email?: string;
  is_active?: boolean;
}

export interface CondominiumResponse {
  data: Condominium;
  message: string;
  timestamp: string;
}

export interface CondominiumsListResponse {
  data: Condominium[];
  total: number;
  skip: number;
  limit: number;
  message: string;
  timestamp: string;
}
