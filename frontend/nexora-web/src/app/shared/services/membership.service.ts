/**
 * Servicio de Membresías
 * FASE 4 - Frontend Angular
 */

import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  Membership,
  CreateMembershipRequest,
  UpdateMembershipRequest,
  MembershipResponse,
  MembershipsListResponse
} from '../models';

@Injectable({
  providedIn: 'root'
})
export class MembershipService {
  private apiUrl = '/api/tenant/memberships';

  constructor(private http: HttpClient) {}

  /**
   * Obtener todas las membresías
   */
  getMemberships(skip: number = 0, limit: number = 10): Observable<MembershipsListResponse> {
    let params = new HttpParams()
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<MembershipsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener membresías de una organización
   */
  getMembershipsByOrganization(organizationId: string, skip: number = 0, limit: number = 10): Observable<MembershipsListResponse> {
    let params = new HttpParams()
      .set('organization_id', organizationId)
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<MembershipsListResponse>(this.apiUrl, { params });
  }

  /**
   * Obtener membresía por ID
   */
  getMembershipById(id: string): Observable<MembershipResponse> {
    return this.http.get<MembershipResponse>(`${this.apiUrl}/${id}`);
  }

  /**
   * Obtener membresías de un conjunto
   */
  getMembershipsByCondominium(condominiumId: string, skip: number = 0, limit: number = 10): Observable<MembershipsListResponse> {
    let params = new HttpParams()
      .set('condominium_id', condominiumId)
      .set('skip', skip.toString())
      .set('limit', limit.toString());

    return this.http.get<MembershipsListResponse>(this.apiUrl, { params });
  }

  /**
   * Crear nueva membresía
   */
  createMembership(request: CreateMembershipRequest): Observable<MembershipResponse> {
    return this.http.post<MembershipResponse>(this.apiUrl, request);
  }

  /**
   * Actualizar membresía
   */
  updateMembership(id: string, request: UpdateMembershipRequest): Observable<MembershipResponse> {
    return this.http.put<MembershipResponse>(`${this.apiUrl}/${id}`, request);
  }

  /**
   * Eliminar membresía
   */
  deleteMembership(id: string): Observable<MembershipResponse> {
    return this.http.delete<MembershipResponse>(`${this.apiUrl}/${id}`);
  }

  /**
   * Activar membresía
   */
  activateMembership(id: string): Observable<MembershipResponse> {
    return this.http.post<MembershipResponse>(`${this.apiUrl}/${id}/activate`, {});
  }
}
