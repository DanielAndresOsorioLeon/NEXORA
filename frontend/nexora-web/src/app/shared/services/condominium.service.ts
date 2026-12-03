/**
 * Servicio de Conjuntos (Condominios)
 * FASE 4 - Frontend Angular
 */

import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  Condominium,
  CreateCondominiumRequest,
  UpdateCondominiumRequest,
  CondominiumResponse,
  CondominiumsListResponse
} from '../models';

@Injectable({
  providedIn: 'root'
})
export class CondominiumService {
  private apiUrl = '/api/tenant/condominiums';

  constructor(private http: HttpClient) {}

  /**
   * Obtener todos los conjuntos
   */
  getCondominiums(skip: number = 0, limit: number = 10): Observable<CondominiumsListResponse> {
    let params = new HttpParams()
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<CondominiumsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener conjuntos de una organización
   */
  getCondominiumsByOrganization(organizationId: string, skip: number = 0, limit: number = 10): Observable<CondominiumsListResponse> {
    let params = new HttpParams()
      .set('organization_id', organizationId)
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<CondominiumsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener conjunto por ID
   */
  getCondominiumById(id: string): Observable<CondominiumResponse> {
    return this.http.get<CondominiumResponse>(`${this.apiUrl}/${id}`);
  }

  /**
   * Crear nuevo conjunto
   */
  createCondominium(request: CreateCondominiumRequest): Observable<CondominiumResponse> {
    return this.http.post<CondominiumResponse>(this.apiUrl, request);
  }

  /**
   * Actualizar conjunto
   */
  updateCondominium(id: string, request: UpdateCondominiumRequest): Observable<CondominiumResponse> {
    return this.http.put<CondominiumResponse>(`${this.apiUrl}/${id}`, request);
  }

  /**
   * Eliminar conjunto
   */
  deleteCondominium(id: string): Observable<CondominiumResponse> {
    return this.http.delete<CondominiumResponse>(`${this.apiUrl}/${id}`);
  }

  /**
   * Activar conjunto
   */
  activateCondominium(id: string): Observable<CondominiumResponse> {
    return this.http.post<CondominiumResponse>(`${this.apiUrl}/${id}/activate`, {});
  }
}
