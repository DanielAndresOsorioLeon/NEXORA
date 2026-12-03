/**
 * Servicio de Auditoría
 * FASE 4 - Frontend Angular
 */

import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  AuditLog,
  AuditLogsListResponse,
  AuditFilterParams
} from '../models';

@Injectable({
  providedIn: 'root'
})
export class AuditService {
  private apiUrl = '/api/tenant/audit-logs';

  constructor(private http: HttpClient) {}

  /**
   * Obtener todos los registros de auditoría
   */
  getAudits(skip: number = 0, limit: number = 50): Observable<AuditLogsListResponse> {
    let params = new HttpParams()
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<AuditLogsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener auditoría por ID
   */
  getAuditById(id: string): Observable<any> {
    return this.http.get<any>(`${this.apiUrl}/${id}`);
  }

  /**
   * Obtener auditoría de un recurso específico
   */
  getAuditsByResource(resourceType: string, resourceId: string, skip: number = 0, limit: number = 50): Observable<AuditLogsListResponse> {
    let params = new HttpParams()
      .set('resource_type', resourceType)
      .set('resource_id', resourceId)
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<AuditLogsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener auditoría de una organización
   */
  getAuditLogs(organizationId: string, skip: number = 0, limit: number = 50): Observable<AuditLogsListResponse> {
    let params = new HttpParams()
      .set('organization_id', organizationId)
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<AuditLogsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener auditoría con filtros avanzados
   */
  getAuditLogsFiltered(filters: AuditFilterParams): Observable<AuditLogsListResponse> {
    let params = new HttpParams();

    if (filters.skip !== undefined) params = params.set('skip', filters.skip.toString());
    if (filters.limit !== undefined) params = params.set('limit', filters.limit.toString());
    if (filters.entity_type !== undefined) params = params.set('entity_type', filters.entity_type);
    if (filters.action !== undefined) params = params.set('action', filters.action);
    if (filters.start_date !== undefined) params = params.set('start_date', filters.start_date);
    if (filters.end_date !== undefined) params = params.set('end_date', filters.end_date);

    return this.http.get<AuditLogsListResponse>(this.apiUrl, { params });
  }

  /**
   * Exportar auditoría a CSV
   */
  exportAuditLogs(organizationId: string): Observable<Blob> {
    let params = new HttpParams().set('organization_id', organizationId);
    return this.http.get(`${this.apiUrl}/export`, { 
      params, 
      responseType: 'blob' 
    });
  }
}
