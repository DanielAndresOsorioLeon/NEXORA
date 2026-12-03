/**
 * Modelos de Auditoría
 * FASE 4 - Frontend Angular
 */

export interface AuditLog {
  id: string;
  audit_id?: string;
  user_id: string;
  user_name?: string;
  organization_id: string;
  condominium_id?: string;
  action: string;
  entity_type?: string;
  resource_type: string;
  resource_id: string;
  entity_id?: string;
  old_values?: Record<string, any>;
  new_values?: Record<string, any>;
  ip_address?: string;
  user_agent?: string;
  description?: string;
  metadata?: Record<string, any>;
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
  REVOKE = 'REVOKE',
  RESTORE = 'RESTORE'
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
  total: number;
  skip: number;
  limit: number;
  message: string;
  timestamp: string;
}

export interface AuditFilterParams {
  skip?: number;
  limit?: number;
  entity_type?: EntityType;
  action?: AuditAction;
  start_date?: string;
  end_date?: string;
}
