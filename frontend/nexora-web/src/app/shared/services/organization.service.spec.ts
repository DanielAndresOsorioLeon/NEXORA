/**
 * Tests para Servicio de Organizaciones
 * FASE 4 - Frontend Angular
 */

import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';
import { OrganizationService } from './organization.service';
import {
  Organization,
  CreateOrganizationRequest,
  UpdateOrganizationRequest,
  OrganizationResponse,
  OrganizationsListResponse
} from '../models';

describe('OrganizationService', () => {
  let service: OrganizationService;
  let httpMock: HttpTestingController;
  const apiUrl = '/api/tenant/organizations';

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [OrganizationService]
    });

    service = TestBed.inject(OrganizationService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  describe('getOrganizations', () => {
    it('should fetch organizations with pagination', (done) => {
      const mockResponse: OrganizationsListResponse = {
        data: [
          {
            id: '1',
            name: 'Organization 1',
            organization_type: 'COMPANY',
            address: 'Street 1',
            city: 'City 1',
            state: 'State 1',
            postal_code: '12345',
            phone: '1234567890',
            email: 'org1@example.com',
            is_active: true,
            created_at: new Date('2024-01-01')
          }
        ],
        total: 1
      };

      service.getOrganizations(0, 10).subscribe(response => {
        expect(response).toEqual(mockResponse);
        expect(response.data.length).toBe(1);
        expect(response.total).toBe(1);
        done();
      });

      const req = httpMock.expectOne(req => req.url === apiUrl);
      expect(req.request.method).toBe('GET');
      expect(req.request.params.get('skip')).toBe('0');
      expect(req.request.params.get('limit')).toBe('10');
      req.flush(mockResponse);
    });

    it('should use default pagination values', (done) => {
      const mockResponse: OrganizationsListResponse = {
        data: [],
        total: 0
      };

      service.getOrganizations().subscribe(() => {
        done();
      });

      const req = httpMock.expectOne(req => req.url === apiUrl);
      expect(req.request.params.get('skip')).toBe('0');
      expect(req.request.params.get('limit')).toBe('10');
      req.flush(mockResponse);
    });
  });

  describe('getOrganizationById', () => {
    it('should fetch single organization by id', (done) => {
      const mockResponse: OrganizationResponse = {
        data: {
          id: '1',
          name: 'Organization 1',
          organization_type: 'COMPANY',
          address: 'Street 1',
          city: 'City 1',
          state: 'State 1',
          postal_code: '12345',
          phone: '1234567890',
          email: 'org1@example.com',
          is_active: true,
          created_at: new Date('2024-01-01')
        }
      };

      service.getOrganizationById('1').subscribe(response => {
        expect(response.data.id).toBe('1');
        expect(response.data.name).toBe('Organization 1');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/1`);
      expect(req.request.method).toBe('GET');
      req.flush(mockResponse);
    });
  });

  describe('createOrganization', () => {
    it('should create new organization', (done) => {
      const request: CreateOrganizationRequest = {
        name: 'New Organization',
        organization_type: 'COMPANY',
        address: 'Street 1',
        city: 'City 1',
        state: 'State 1',
        postal_code: '12345',
        phone: '1234567890',
        email: 'neworg@example.com'
      };

      const mockResponse: OrganizationResponse = {
        data: {
          id: 'new-id',
          ...request,
          is_active: true,
          created_at: new Date()
        }
      };

      service.createOrganization(request).subscribe(response => {
        expect(response.data.id).toBe('new-id');
        expect(response.data.name).toBe('New Organization');
        done();
      });

      const req = httpMock.expectOne(apiUrl);
      expect(req.request.method).toBe('POST');
      expect(req.request.body).toEqual(request);
      req.flush(mockResponse);
    });
  });

  describe('updateOrganization', () => {
    it('should update existing organization', (done) => {
      const updateRequest: UpdateOrganizationRequest = {
        name: 'Updated Organization',
        city: 'Updated City'
      };

      const mockResponse: OrganizationResponse = {
        data: {
          id: '1',
          name: 'Updated Organization',
          organization_type: 'COMPANY',
          address: 'Street 1',
          city: 'Updated City',
          state: 'State 1',
          postal_code: '12345',
          phone: '1234567890',
          email: 'org1@example.com',
          is_active: true,
          created_at: new Date()
        }
      };

      service.updateOrganization('1', updateRequest).subscribe(response => {
        expect(response.data.name).toBe('Updated Organization');
        expect(response.data.city).toBe('Updated City');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/1`);
      expect(req.request.method).toBe('PUT');
      expect(req.request.body).toEqual(updateRequest);
      req.flush(mockResponse);
    });
  });

  describe('deleteOrganization', () => {
    it('should delete organization', (done) => {
      const mockResponse: OrganizationResponse = {
        data: {
          id: '1',
          name: 'Organization 1',
          organization_type: 'COMPANY',
          address: 'Street 1',
          city: 'City 1',
          state: 'State 1',
          postal_code: '12345',
          phone: '1234567890',
          email: 'org1@example.com',
          is_active: false,
          created_at: new Date()
        }
      };

      service.deleteOrganization('1').subscribe(response => {
        expect(response.data.id).toBe('1');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/1`);
      expect(req.request.method).toBe('DELETE');
      req.flush(mockResponse);
    });
  });
});
