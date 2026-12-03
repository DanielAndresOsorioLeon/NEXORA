/**
 * Tests para Servicio de Conjuntos (Condominiums)
 * FASE 4 - Frontend Angular
 */

import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';
import { CondominiumService } from './condominium.service';
import {
  Condominium,
  CreateCondominiumRequest,
  UpdateCondominiumRequest,
  CondominiumResponse,
  CondominiumsListResponse
} from '../models';

describe('CondominiumService', () => {
  let service: CondominiumService;
  let httpMock: HttpTestingController;
  const apiUrl = '/api/tenant/condominiums';

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [CondominiumService]
    });

    service = TestBed.inject(CondominiumService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  describe('getAllCondominiums', () => {
    it('should fetch condominiums with pagination', (done) => {
      const mockResponse: CondominiumsListResponse = {
        data: [
          {
            id: '1',
            organization_id: 'org-1',
            name: 'Condominium 1',
            address: 'Street 1',
            city: 'City 1',
            state: 'State 1',
            postal_code: '12345',
            total_units: 50,
            condominium_type: 'RESIDENTIAL',
            is_active: true,
            created_at: new Date('2024-01-01')
          }
        ],
        total: 1
      };

      service.getAllCondominiums(0, 10).subscribe(response => {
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
  });

  describe('getCondominiumsByOrganization', () => {
    it('should fetch condominiums by organization id', (done) => {
      const mockResponse: CondominiumsListResponse = {
        data: [
          {
            id: '1',
            organization_id: 'org-1',
            name: 'Condominium 1',
            address: 'Street 1',
            city: 'City 1',
            state: 'State 1',
            postal_code: '12345',
            total_units: 50,
            condominium_type: 'RESIDENTIAL',
            is_active: true,
            created_at: new Date('2024-01-01')
          }
        ],
        total: 1
      };

      service.getCondominiumsByOrganization('org-1', 0, 10).subscribe(response => {
        expect(response.data[0].organization_id).toBe('org-1');
        done();
      });

      const req = httpMock.expectOne(req => req.url === `${apiUrl}/organization/org-1`);
      expect(req.request.method).toBe('GET');
      req.flush(mockResponse);
    });
  });

  describe('getCondominiumById', () => {
    it('should fetch single condominium by id', (done) => {
      const mockResponse: CondominiumResponse = {
        data: {
          id: '1',
          organization_id: 'org-1',
          name: 'Condominium 1',
          address: 'Street 1',
          city: 'City 1',
          state: 'State 1',
          postal_code: '12345',
          total_units: 50,
          condominium_type: 'RESIDENTIAL',
          is_active: true,
          created_at: new Date('2024-01-01')
        }
      };

      service.getCondominiumById('1').subscribe(response => {
        expect(response.data.id).toBe('1');
        expect(response.data.name).toBe('Condominium 1');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/1`);
      expect(req.request.method).toBe('GET');
      req.flush(mockResponse);
    });
  });

  describe('createCondominium', () => {
    it('should create new condominium', (done) => {
      const request: CreateCondominiumRequest = {
        organization_id: 'org-1',
        name: 'New Condominium',
        address: 'Street 1',
        city: 'City 1',
        state: 'State 1',
        postal_code: '12345',
        total_units: 50,
        condominium_type: 'RESIDENTIAL'
      };

      const mockResponse: CondominiumResponse = {
        data: {
          id: 'new-id',
          ...request,
          is_active: true,
          created_at: new Date()
        }
      };

      service.createCondominium(request).subscribe(response => {
        expect(response.data.id).toBe('new-id');
        expect(response.data.name).toBe('New Condominium');
        done();
      });

      const req = httpMock.expectOne(apiUrl);
      expect(req.request.method).toBe('POST');
      expect(req.request.body).toEqual(request);
      req.flush(mockResponse);
    });
  });

  describe('updateCondominium', () => {
    it('should update existing condominium', (done) => {
      const updateRequest: UpdateCondominiumRequest = {
        name: 'Updated Condominium',
        city: 'Updated City'
      };

      const mockResponse: CondominiumResponse = {
        data: {
          id: '1',
          organization_id: 'org-1',
          name: 'Updated Condominium',
          address: 'Street 1',
          city: 'Updated City',
          state: 'State 1',
          postal_code: '12345',
          total_units: 50,
          condominium_type: 'RESIDENTIAL',
          is_active: true,
          created_at: new Date()
        }
      };

      service.updateCondominium('1', updateRequest).subscribe(response => {
        expect(response.data.name).toBe('Updated Condominium');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/1`);
      expect(req.request.method).toBe('PUT');
      req.flush(mockResponse);
    });
  });

  describe('deleteCondominium', () => {
    it('should delete condominium', (done) => {
      const mockResponse: CondominiumResponse = {
        data: {
          id: '1',
          organization_id: 'org-1',
          name: 'Condominium 1',
          address: 'Street 1',
          city: 'City 1',
          state: 'State 1',
          postal_code: '12345',
          total_units: 50,
          condominium_type: 'RESIDENTIAL',
          is_active: false,
          created_at: new Date()
        }
      };

      service.deleteCondominium('1').subscribe(response => {
        expect(response.data.id).toBe('1');
        done();
      });

      const req = httpMock.expectOne(`${apiUrl}/1`);
      expect(req.request.method).toBe('DELETE');
      req.flush(mockResponse);
    });
  });
});
