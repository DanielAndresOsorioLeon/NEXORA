/**
 * Componente de Lista de Organizaciones
 * FASE 4 - Frontend Angular
 */

import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule, Router } from '@angular/router';
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSortModule, Sort } from '@angular/material/sort';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { OrganizationService } from '../../../../shared/services/organization.service';
import { Organization } from '../../../../shared/models';

@Component({
  selector: 'app-organizations-list',
  standalone: true,
  imports: [
    CommonModule,
    FormsModule,
    RouterModule,
    MatTableModule,
    MatPaginatorModule,
    MatSortModule,
    MatButtonModule,
    MatIconModule,
    MatInputModule,
    MatFormFieldModule,
    MatProgressSpinnerModule
  ],
  templateUrl: './organizations-list.component.html',
  styleUrls: ['./organizations-list.component.scss']
})
export class OrganizationsListComponent implements OnInit, OnDestroy {
  organizations: Organization[] = [];
  displayedColumns: string[] = ['name', 'type', 'city', 'status', 'createdAt', 'actions'];
  
  isLoading = false;
  totalItems = 0;
  pageSize = 10;
  currentPage = 0;
  
  searchTerm = '';
  
  private destroy$ = new Subject<void>();

  constructor(
    private organizationService: OrganizationService,
    private router: Router
  ) {}

  ngOnInit(): void {
    this.loadOrganizations();
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadOrganizations(): void {
    this.isLoading = true;
    this.organizationService
      .getOrganizations(this.currentPage * this.pageSize, this.pageSize)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.organizations = response.data;
          this.totalItems = response.total;
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar organizaciones:', error);
          this.isLoading = false;
        }
      });
  }

  onPageChange(event: PageEvent): void {
    this.currentPage = event.pageIndex;
    this.pageSize = event.pageSize;
    this.loadOrganizations();
  }

  onSortChange(sort: Sort): void {
    // La implementación dependerá de cómo el backend maneje el ordenamiento
    console.log('Sort:', sort);
  }

  onSearch(): void {
    this.currentPage = 0;
    if (this.searchTerm.trim()) {
      // Implementar búsqueda en el servicio si es necesario
      this.loadOrganizations();
    } else {
      this.loadOrganizations();
    }
  }

  viewOrganization(id: string): void {
    this.router.navigate(['/organizations', id]);
  }

  editOrganization(id: string): void {
    this.router.navigate(['/organizations', id, 'edit']);
  }

  deleteOrganization(id: string): void {
    if (confirm('¿Estás seguro de que deseas eliminar esta organización?')) {
      this.organizationService
        .deleteOrganization(id)
        .pipe(takeUntil(this.destroy$))
        .subscribe({
          next: () => {
            this.loadOrganizations();
          },
          error: (error) => {
            console.error('Error al eliminar organización:', error);
          }
        });
    }
  }

  createOrganization(): void {
    this.router.navigate(['/organizations/new']);
  }

  getStatusClass(status: string): string {
    return `status-${status.toLowerCase()}`;
  }

  getTypeLabel(type: string): string {
    const typeMap: { [key: string]: string } = {
      COMPANY: 'Empresa',
      INDEPENDENT: 'Independiente',
      HOA: 'Asociación de Propietarios'
    };
    return typeMap[type] || type;
  }
}
