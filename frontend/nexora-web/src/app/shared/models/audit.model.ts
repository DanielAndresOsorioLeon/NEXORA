/**
 * Modelos de Auditoría
 * FASE 4 - Frontend Angular
 */

export interface AuditLog {
  audit_id: string;
  user_id: string;
  organization_id: string;
  condominium_id: string;
  action: AuditAction;
  entity_type: EntityType;
  entity_id: string;
  old_values?: Record<string, any>;
  new_values?: Record<string, any>;
  ip_address: string;
  user_agent: string;
  timestamp: string;
}

export enum AuditAction {
  CREATE = 'CREATE',
  UPDATE = 'UPDATE',
  DELETE = 'DELETE',
  READ = 'READ',
  LOGIN = 'LOGIN',
  LOGOUT = 'LOGOUT',
  GRANT = 'GRANT',
  REVOKE = 'REVOKE'
}

export enum EntityType {
  ORGANIZATION = 'ORGANIZATION',
  CONDOMINIUM = 'CONDOMINIUM',
  USER = 'USER',
  MEMBERSHIP = 'MEMBERSHIP',
  ROLE = 'ROLE',
  PERMISSION = 'PERMISSION'
}

export interface AuditLogResponse {
  data: AuditLog;
  message: string;
  timestamp: string;
}

export interface AuditLogsListResponse {
  data: AuditLog[];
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

export interface AuditFilterParams {
  skip?: number;
  limit?: number;
  entity_type?: EntityType;
  action?: AuditAction;
  start_date?: string;
  end_date?: string;
}
