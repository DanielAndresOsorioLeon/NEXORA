/**
 * Componente de Detalle de Membresía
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
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { MembershipService } from '../../../../shared/services/membership.service';
import { AuditService } from '../../../../shared/services/audit.service';
import { Membership } from '../../../../shared/models';

@Component({
  selector: 'app-memberships-detail',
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
    MatTableModule
  ],
  templateUrl: './memberships-detail.component.html',
  styleUrls: ['./memberships-detail.component.scss']
})
export class MembershipsDetailComponent implements OnInit, OnDestroy {
  membership: Membership | null = null;
  auditHistory: any[] = [];
  
  isLoading = false;
  membershipId: string | null = null;
  
  auditColumns: string[] = ['action', 'timestamp', 'changes'];
  selectedTabIndex = 0;

  private destroy$ = new Subject<void>();

  constructor(
    private membershipService: MembershipService,
    private auditService: AuditService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.membershipId = this.activatedRoute.snapshot.paramMap.get('id');
    if (this.membershipId) {
      this.loadMembershipData();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadMembershipData(): void {
    if (!this.membershipId) return;

    this.isLoading = true;
    
    this.membershipService
      .getMembershipById(this.membershipId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.membership = response.data;
          this.loadAuditHistory();
        },
        error: (error) => {
          console.error('Error al cargar membresía:', error);
          this.snackBar.open('Error al cargar la membresía', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  loadAuditHistory(): void {
    if (!this.membershipId) return;

    this.auditService
      .getAuditsByResource('membership', this.membershipId, 0, 100)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.auditHistory = response.data || [];
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar auditoría:', error);
          this.isLoading = false;
        }
      });
  }

  editMembership(): void {
    this.router.navigate(['/memberships', this.membershipId, 'edit']);
  }

  deleteMembership(): void {
    if (!this.membershipId) return;

    if (confirm('¿Estás seguro de que deseas eliminar esta membresía?')) {
      this.membershipService
        .deleteMembership(this.membershipId)
        .pipe(takeUntil(this.destroy$))
        .subscribe({
          next: () => {
            this.snackBar.open('Membresía eliminada', 'Cerrar', { duration: 3000 });
            this.router.navigate(['/memberships']);
          },
          error: (error) => {
            console.error('Error al eliminar membresía:', error);
            this.snackBar.open('Error al eliminar la membresía', 'Cerrar', { duration: 5000 });
          }
        });
    }
  }

  goBack(): void {
    this.router.navigate(['/memberships']);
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

  getStatusClass(status: boolean): string {
    return status ? 'status-active' : 'status-inactive';
  }

  getStatusText(status: boolean): string {
    return status ? 'Activo' : 'Inactivo';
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
}
