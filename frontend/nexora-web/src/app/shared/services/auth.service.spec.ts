/**
 * Tests para Servicio de Autenticación
 * FASE 4 - Frontend Angular
 */

import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';
import { AuthService } from './auth.service';
import { AuthCredentials, AuthResponse, User } from '../models';

describe('AuthService', () => {
  let service: AuthService;
  let httpMock: HttpTestingController;
  const apiUrl = '/api/identity';

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [AuthService]
    });

    service = TestBed.inject(AuthService);
    httpMock = TestBed.inject(HttpTestingController);
    localStorage.clear();
  });

  afterEach(() => {
    httpMock.verify();
    localStorage.clear();
  });

  describe('login', () => {
    it('should send login credentials to API and store token', (done) => {
      const credentials: AuthCredentials = {
        email: 'test@example.com',
        password: 'password123'
      };

      const mockResponse: AuthResponse = {
        access_token: 'mock-token-123',
        user: {
          id: '1',
          email: 'test@example.com',
          name: 'Test User',
          role: 'admin'
        }
      };

      service.login(credentials).subscribe(response => {
        expect(response).toEqual(mockResponse);
        expect(service.getToken()).toBe('mock-token-123');
        expect(service.getCurrentUser()?.email).toBe('test@example.com');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/login`);
      expect(req.request.method).toBe('POST');
      expect(req.request.body).toEqual(credentials);
      req.flush(mockResponse);
    });

    it('should handle login error', (done) => {
      const credentials: AuthCredentials = {
        email: 'test@example.com',
        password: 'wrongpassword'
      };

      service.login(credentials).subscribe(
        () => fail('should have failed'),
        (error) => {
          expect(error.status).toBe(401);
          done();
        }
      );

      const req = httpMock.expectOne(`${apiUrl}/login`);
      req.flush('Unauthorized', { status: 401, statusText: 'Unauthorized' });
    });
  });

  describe('logout', () => {
    it('should clear storage and reset subjects', () => {
      localStorage.setItem('token', 'mock-token');
      localStorage.setItem('user', JSON.stringify({ id: '1', email: 'test@example.com' }));

      service.logout();

      expect(service.getToken()).toBeNull();
      expect(service.getCurrentUser()).toBeNull();
      expect(localStorage.getItem('token')).toBeNull();
    });
  });

  describe('isAuthenticated', () => {
    it('should return true when token is valid', () => {
      // Create a token that expires far in the future
      const futureDate = Math.floor(Date.now() / 1000) + 3600; // 1 hour from now
      const payload = { exp: futureDate };
      const token = `header.${btoa(JSON.stringify(payload))}.signature`;

      localStorage.setItem('token', token);

      expect(service.isAuthenticated()).toBe(true);
    });

    it('should return false when token is expired', () => {
      // Create a token that expired in the past
      const pastDate = Math.floor(Date.now() / 1000) - 3600; // 1 hour ago
      const payload = { exp: pastDate };
      const token = `header.${btoa(JSON.stringify(payload))}.signature`;

      localStorage.setItem('token', token);

      expect(service.isAuthenticated()).toBe(false);
    });

    it('should return false when no token exists', () => {
      localStorage.removeItem('token');
      expect(service.isAuthenticated()).toBe(false);
    });
  });

  describe('getCurrentUser', () => {
    it('should return current user from subject', () => {
      const mockUser: User = {
        id: '1',
        email: 'test@example.com',
        name: 'Test User',
        role: 'admin'
      };

      localStorage.setItem('user', JSON.stringify(mockUser));

      // Re-create service to load from storage
      const newService = new AuthService(TestBed.inject(HttpClientTestingModule) as any);
      
      expect(newService.getCurrentUser()).toEqual(mockUser);
    });
  });

  describe('getToken', () => {
    it('should return current token from subject', () => {
      localStorage.setItem('token', 'test-token-123');

      // Re-create service to load from storage
      const newService = new AuthService(TestBed.inject(HttpClientTestingModule) as any);
      
      expect(newService.getToken()).toBe('test-token-123');
    });
  });
});
