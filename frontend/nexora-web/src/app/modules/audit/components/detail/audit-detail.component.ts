/**
 * Componente de Detalle de Auditoría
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
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { AuditService } from '../../../../shared/services/audit.service';

@Component({
  selector: 'app-audit-detail',
  standalone: true,
  imports: [
    CommonModule,
    RouterModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatCardModule,
    MatDividerModule,
    MatSnackBarModule
  ],
  templateUrl: './audit-detail.component.html',
  styleUrls: ['./audit-detail.component.scss']
})
export class AuditDetailComponent implements OnInit, OnDestroy {
  auditRecord: any = null;
  
  isLoading = false;
  auditId: string | null = null;

  private destroy$ = new Subject<void>();

  constructor(
    private auditService: AuditService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.auditId = this.activatedRoute.snapshot.paramMap.get('id');
    if (this.auditId) {
      this.loadAuditDetail();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadAuditDetail(): void {
    if (!this.auditId) return;

    this.isLoading = true;
    
    this.auditService
      .getAuditById(this.auditId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.auditRecord = response.data;
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar registro de auditoría:', error);
          this.snackBar.open('Error al cargar el registro', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  goBack(): void {
    this.router.navigate(['/audit']);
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

  formatJson(value: any): string {
    return JSON.stringify(value, null, 2);
  }
}
