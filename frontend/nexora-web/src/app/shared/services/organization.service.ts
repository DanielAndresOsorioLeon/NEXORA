/**
 * Servicio de Organizaciones
 * FASE 4 - Frontend Angular
 */

import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  Organization,
  CreateOrganizationRequest,
  UpdateOrganizationRequest,
  OrganizationResponse,
  OrganizationsListResponse
} from '../models';

@Injectable({
  providedIn: 'root'
})
export class OrganizationService {
  private apiUrl = '/api/tenant/organizations';

  constructor(private http: HttpClient) {}

  /**
   * Obtener todas las organizaciones
   */
  getOrganizations(skip: number = 0, limit: number = 10): Observable<OrganizationsListResponse> {
    let params = new HttpParams()
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<OrganizationsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener organización por ID
   */
  getOrganizationById(id: string): Observable<OrganizationResponse> {
    return this.http.get<OrganizationResponse>(`${this.apiUrl}/${id}`);
  }

  /**
   * Crear nueva organización
   */
  createOrganization(request: CreateOrganizationRequest): Observable<OrganizationResponse> {
    return this.http.post<OrganizationResponse>(this.apiUrl, request);
  }

  /**
   * Actualizar organización
   */
  updateOrganization(id: string, request: UpdateOrganizationRequest): Observable<OrganizationResponse> {
    return this.http.put<OrganizationResponse>(`${this.apiUrl}/${id}`, request);
  }

  /**
   * Desactivar organización
   */
  deactivateOrganization(id: string): Observable<OrganizationResponse> {
    return this.http.delete<OrganizationResponse>(`${this.apiUrl}/${id}`);
  }

  /**
   * Activar organización
   */
  activateOrganization(id: string): Observable<OrganizationResponse> {
    return this.http.post<OrganizationResponse>(`${this.apiUrl}/${id}/activate`, {});
  }
}
