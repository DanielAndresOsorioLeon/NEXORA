/**
 * Componente de Lista de Auditoría
 * FASE 4 - Frontend Angular
 */

import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { RouterModule, Router } from '@angular/router';
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSortModule } from '@angular/material/sort';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatTooltipModule } from '@angular/material/tooltip';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { AuditService } from '../../../../shared/services/audit.service';

@Component({
  selector: 'app-audit-list',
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
    MatProgressSpinnerModule,
    MatTooltipModule,
    MatSnackBarModule
  ],
  templateUrl: './audit-list.component.html',
  styleUrls: ['./audit-list.component.scss']
})
export class AuditListComponent implements OnInit, OnDestroy {
  auditRecords: any[] = [];
  displayedColumns: string[] = ['action', 'user', 'resource', 'timestamp', 'details', 'actions'];
  
  isLoading = false;
  totalItems = 0;
  pageSize = 10;
  currentPage = 0;
  
  searchTerm = '';
  
  private destroy$ = new Subject<void>();

  constructor(
    private auditService: AuditService,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.loadAuditRecords();
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadAuditRecords(): void {
    this.isLoading = true;
    this.auditService
      .getAudits(this.currentPage * this.pageSize, this.pageSize)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.auditRecords = response.data;
          this.totalItems = response.total;
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar auditoría:', error);
          this.snackBar.open('Error al cargar los registros de auditoría', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  onPageChange(event: PageEvent): void {
    this.currentPage = event.pageIndex;
    this.pageSize = event.pageSize;
    this.loadAuditRecords();
  }

  onSearch(): void {
    this.currentPage = 0;
    this.loadAuditRecords();
  }

  viewAudit(id: string): void {
    this.router.navigate(['/audit', id]);
  }

  getActionLabel(action: string): string {
    const actionMap: { [key: string]: string } = {
      CREATE: 'Creado',
      UPDATE: 'Actualizado',
      DELETE: 'Eliminado',
      RESTORE: 'Restaurado'
    };
    return actionMap[action] || action;
  }

  getActionClass(action: string): string {
    return `action-${action.toLowerCase()}`;
  }

  getResourceLabel(resource: string): string {
    const resourceMap: { [key: string]: string } = {
      organization: 'Organización',
      condominium: 'Conjunto',
      membership: 'Membresía',
      user: 'Usuario'
    };
    return resourceMap[resource.toLowerCase()] || resource;
  }
}
