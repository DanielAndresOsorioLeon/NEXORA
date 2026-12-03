/**
 * Componente de Detalle de Conjunto
 * FASE 4 - Frontend Angular
 */

import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule, ActivatedRoute, Router } from '@angular/router';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatCardModule } from '@angular/material/card';
import { MatDividerModule } from '@angular/material/divider';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatTabsModule } from '@angular/material/tabs';
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule } from '@angular/material/paginator';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { CondominiumService } from '../../../../shared/services/condominium.service';
import { MembershipService } from '../../../../shared/services/membership.service';
import { Condominium, Membership } from '../../../../shared/models';

@Component({
  selector: 'app-condominiums-detail',
  standalone: true,
  imports: [
    CommonModule,
    RouterModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatCardModule,
    MatDividerModule,
    MatSnackBarModule,
    MatTabsModule,
    MatTableModule,
    MatPaginatorModule
  ],
  templateUrl: './condominiums-detail.component.html',
  styleUrls: ['./condominiums-detail.component.scss']
})
export class CondominiumsDetailComponent implements OnInit, OnDestroy {
  condominium: Condominium | null = null;
  memberships: Membership[] = [];
  
  isLoading = false;
  condominiumId: string | null = null;
  
  membershipColumns: string[] = ['name', 'email', 'role', 'status'];
  selectedTabIndex = 0;

  private destroy$ = new Subject<void>();

  constructor(
    private condominiumService: CondominiumService,
    private membershipService: MembershipService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.condominiumId = this.activatedRoute.snapshot.paramMap.get('id');
    if (this.condominiumId) {
      this.loadCondominiumData();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadCondominiumData(): void {
    if (!this.condominiumId) return;

    this.isLoading = true;
    
    this.condominiumService
      .getCondominiumById(this.condominiumId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.condominium = response.data;
          this.loadMemberships();
        },
        error: (error) => {
          console.error('Error al cargar conjunto:', error);
          this.snackBar.open('Error al cargar el conjunto', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  loadMemberships(): void {
    if (!this.condominiumId) return;

    this.membershipService
      .getMembershipsByCondominium(this.condominiumId, 0, 100)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.memberships = response.data || [];
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar membresías:', error);
          this.isLoading = false;
        }
      });
  }

  editCondominium(): void {
    this.router.navigate(['/condominiums', this.condominiumId, 'edit']);
  }

  deleteCondominium(): void {
    if (!this.condominiumId) return;

    if (confirm('¿Estás seguro de que deseas eliminar este conjunto?')) {
      this.condominiumService
        .deleteCondominium(this.condominiumId)
        .pipe(takeUntil(this.destroy$))
        .subscribe({
          next: () => {
            this.snackBar.open('Conjunto eliminado', 'Cerrar', { duration: 3000 });
            this.router.navigate(['/condominiums']);
          },
          error: (error) => {
            console.error('Error al eliminar conjunto:', error);
            this.snackBar.open('Error al eliminar el conjunto', 'Cerrar', { duration: 5000 });
          }
        });
    }
  }

  goBack(): void {
    this.router.navigate(['/condominiums']);
  }

  getTypeLabel(type: string): string {
    const typeMap: { [key: string]: string } = {
      APARTMENT_BUILDING: 'Edificio de Apartamentos',
      TOWNHOUSE_COMPLEX: 'Complejo de Townhouses',
      GATED_COMMUNITY: 'Comunidad Cerrada',
      COMMERCIAL: 'Comercial',
      MIXED_USE: 'Uso Mixto'
    };
    return typeMap[type] || type;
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
