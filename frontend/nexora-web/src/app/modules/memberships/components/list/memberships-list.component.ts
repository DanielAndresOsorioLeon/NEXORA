/**
 * Componente de Lista de Membresías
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
import { MatTooltipModule } from '@angular/material/tooltip';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { MembershipService } from '../../../../shared/services/membership.service';
import { Membership } from '../../../../shared/models';

@Component({
  selector: 'app-memberships-list',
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
  templateUrl: './memberships-list.component.html',
  styleUrls: ['./memberships-list.component.scss']
})
export class MembershipsListComponent implements OnInit, OnDestroy {
  memberships: Membership[] = [];
  displayedColumns: string[] = ['name', 'email', 'role', 'condominium', 'status', 'actions'];
  
  isLoading = false;
  totalItems = 0;
  pageSize = 10;
  currentPage = 0;
  
  searchTerm = '';
  
  private destroy$ = new Subject<void>();

  constructor(
    private membershipService: MembershipService,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.loadMemberships();
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadMemberships(): void {
    this.isLoading = true;
    this.membershipService
      .getMemberships(this.currentPage * this.pageSize, this.pageSize)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.memberships = response.data;
          this.totalItems = response.total;
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar membresías:', error);
          this.snackBar.open('Error al cargar las membresías', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  onPageChange(event: PageEvent): void {
    this.currentPage = event.pageIndex;
    this.pageSize = event.pageSize;
    this.loadMemberships();
  }

  onSortChange(sort: Sort): void {
    console.log('Sort:', sort);
  }

  onSearch(): void {
    this.currentPage = 0;
    this.loadMemberships();
  }

  viewMembership(id: string): void {
    this.router.navigate(['/memberships', id]);
  }

  editMembership(id: string): void {
    this.router.navigate(['/memberships', id, 'edit']);
  }

  deleteMembership(id: string): void {
    if (confirm('¿Estás seguro de que deseas eliminar esta membresía?')) {
      this.membershipService
        .deleteMembership(id)
        .pipe(takeUntil(this.destroy$))
        .subscribe({
          next: () => {
            this.snackBar.open('Membresía eliminada', 'Cerrar', { duration: 3000 });
            this.loadMemberships();
          },
          error: (error) => {
            console.error('Error al eliminar membresía:', error);
            this.snackBar.open('Error al eliminar la membresía', 'Cerrar', { duration: 5000 });
          }
        });
    }
  }

  createMembership(): void {
    this.router.navigate(['/memberships/new']);
  }

  getStatusClass(status: boolean): string {
    return status ? 'status-active' : 'status-inactive';
  }

  getStatusText(status: boolean): string {
    return status ? 'Activo' : 'Inactivo';
  }

  getRoleLabel(role: string): string {
    const roleMap: { [key: string]: string } = {
      ADMIN: 'Administrador',
      RESIDENT: 'Residente',
      STAFF: 'Personal',
      OWNER: 'Propietario'
    };
    return roleMap[role] || role;
  }
}
