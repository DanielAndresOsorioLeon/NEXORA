/**
 * Modelos de Organizaciones
 * FASE 4 - Frontend Angular
 */

export interface Organization {
  organization_id: string;
  name: string;
  legal_entity_id: string;
  phone: string;
  email: string;
  address: string;
  city: string;
  country: string;
  organization_type: OrganizationType;
  is_active: boolean;
  created_at: string;
  updated_at: string;
}

export enum OrganizationType {
  COMPANY = 'COMPANY',
  INDEPENDENT = 'INDEPENDENT'
}

export interface CreateOrganizationRequest {
  name: string;
  legal_entity_id: string;
  phone: string;
  email: string;
  address: string;
  city: string;
  country: string;
  organization_type: OrganizationType;
}

export interface UpdateOrganizationRequest {
  name?: string;
  phone?: string;
  email?: string;
  address?: string;
  city?: string;
  country?: string;
}

export interface OrganizationResponse {
  data: Organization;
  message: string;
  timestamp: string;
}

export interface OrganizationsListResponse {
  data: Organization[];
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
