/**
 * Modelos de Organizaciones
 * FASE 4 - Frontend Angular
 */

export interface Pagination {
  skip: number;
  limit: number;
  total: number;
  pages: number;
}

export interface Organization {
  id: string;
  name: string;
  legal_entity_id: string;
  phone: string;
  email: string;
  address: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  organization_type: string;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export enum OrganizationType {
  COMPANY = 'COMPANY',
  INDEPENDENT = 'INDEPENDENT',
  HOA = 'HOA'
}

export interface CreateOrganizationRequest {
  name: string;
  legal_entity_id?: string;
  phone: string;
  email: string;
  address: string;
  city: string;
  state: string;
  postal_code: string;
  country?: string;
  organization_type: string;
  is_active?: boolean;
}

export interface UpdateOrganizationRequest {
  name?: string;
  phone?: string;
  email?: string;
  address?: string;
  city?: string;
  state?: string;
  postal_code?: string;
  country?: string;
  organization_type?: string;
  is_active?: boolean;
}

export interface OrganizationResponse {
  data: Organization;
  message: string;
  timestamp: string;
}

export interface OrganizationsListResponse {
  data: Organization[];
  total: number;
  skip: number;
  limit: number;
  message: string;
  timestamp: string;
}
