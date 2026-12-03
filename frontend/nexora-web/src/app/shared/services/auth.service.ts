/**
 * Servicio de Autenticación
 * FASE 4 - Frontend Angular
 */

import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { BehaviorSubject, Observable, tap, catchError, of } from 'rxjs';
import { AuthCredentials, AuthResponse, User, JwtToken } from '../models';

@Injectable({
  providedIn: 'root'
})
export class AuthService {
  private apiUrl = '/api/identity';
  private currentUserSubject = new BehaviorSubject<User | null>(this.getUserFromStorage());
  private tokenSubject = new BehaviorSubject<string | null>(this.getTokenFromStorage());

  public currentUser$ = this.currentUserSubject.asObservable();
  public token$ = this.tokenSubject.asObservable();

  constructor(private http: HttpClient) {
    this.loadUserFromStorage();
  }

  /**
   * Login de usuario
   */
  login(credentials: AuthCredentials): Observable<AuthResponse> {
    return this.http.post<AuthResponse>(`${this.apiUrl}/login`, credentials).pipe(
      tap(response => {
        this.setToken(response.access_token);
        this.setUser(response.user);
      }),
      catchError(error => {
        console.error('Error en login:', error);
        throw error;
      })
    );
  }

  /**
   * Logout de usuario
   */
  logout(): void {
    this.clearStorage();
    this.currentUserSubject.next(null);
    this.tokenSubject.next(null);
  }

  /**
   * Verificar si usuario está autenticado
   */
  isAuthenticated(): boolean {
    const token = this.getTokenFromStorage();
    if (!token) return false;
    
    // Verificar si el token ha expirado
    return !this.isTokenExpired(token);
  }

  /**
   * Obtener usuario actual
   */
  getCurrentUser(): User | null {
    return this.currentUserSubject.value;
  }

  /**
   * Obtener token actual
   */
  getToken(): string | null {
    return this.tokenSubject.value;
  }

  /**
   * Verificar si token ha expirado
   */
  private isTokenExpired(token: string): boolean {
    try {
      const payload = this.decodeToken(token);
      if (!payload.exp) return true;
      
      const expirationDate = new Date(payload.exp * 1000);
      return expirationDate <= new Date();
    } catch (e) {
      return true;
    }
  }

  /**
   * Decodificar JWT token
   */
  private decodeToken(token: string): any {
    try {
      const base64Url = token.split('.')[1];
      const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
      const jsonPayload = decodeURIComponent(
        atob(base64)
          .split('')
          .map((c) => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
          .join('')
      );
      return JSON.parse(jsonPayload);
    } catch (e) {
      console.error('Error decodificando token:', e);
      return {};
    }
  }

  /**
   * Establecer token en memoria y almacenamiento
   */
  private setToken(token: string): void {
    localStorage.setItem('nexora_token', token);
    this.tokenSubject.next(token);
  }

  /**
   * Establecer usuario en memoria y almacenamiento
   */
  private setUser(user: User): void {
    localStorage.setItem('nexora_user', JSON.stringify(user));
    this.currentUserSubject.next(user);
  }

  /**
   * Obtener token del almacenamiento
   */
  private getTokenFromStorage(): string | null {
    return localStorage.getItem('nexora_token');
  }

  /**
   * Obtener usuario del almacenamiento
   */
  private getUserFromStorage(): User | null {
    const user = localStorage.getItem('nexora_user');
    return user ? JSON.parse(user) : null;
  }

  /**
   * Cargar usuario del almacenamiento al inicializar
   */
  private loadUserFromStorage(): void {
    const user = this.getUserFromStorage();
    if (user) {
      this.currentUserSubject.next(user);
    }

    const token = this.getTokenFromStorage();
    if (token) {
      this.tokenSubject.next(token);
    }
  }

  /**
   * Limpiar almacenamiento local
   */
  private clearStorage(): void {
    localStorage.removeItem('nexora_token');
    localStorage.removeItem('nexora_user');
  }
}
