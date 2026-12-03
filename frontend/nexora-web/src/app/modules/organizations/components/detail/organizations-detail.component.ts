/**
 * Componente de Detalle de Organización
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
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { OrganizationService } from '../../../../shared/services/organization.service';
import { CondominiumService } from '../../../../shared/services/condominium.service';
import { MembershipService } from '../../../../shared/services/membership.service';
import { Organization, Condominium, Membership } from '../../../../shared/models';

@Component({
  selector: 'app-organizations-detail',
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
    MatTabsModule
  ],
  templateUrl: './organizations-detail.component.html',
  styleUrls: ['./organizations-detail.component.scss']
})
export class OrganizationsDetailComponent implements OnInit, OnDestroy {
  organization: Organization | null = null;
  condominiums: Condominium[] = [];
  memberships: Membership[] = [];
  
  isLoading = false;
  organizationId: string | null = null;
  
  selectedTabIndex = 0;

  private destroy$ = new Subject<void>();

  constructor(
    private organizationService: OrganizationService,
    private condominiumService: CondominiumService,
    private membershipService: MembershipService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.organizationId = this.activatedRoute.snapshot.paramMap.get('id');
    if (this.organizationId) {
      this.loadOrganizationData();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadOrganizationData(): void {
    if (!this.organizationId) return;

    this.isLoading = true;
    
    this.organizationService
      .getOrganizationById(this.organizationId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.organization = response.data;
          this.loadCondominiums();
          this.loadMemberships();
        },
        error: (error) => {
          console.error('Error al cargar organización:', error);
          this.snackBar.open('Error al cargar la organización', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  loadCondominiums(): void {
    if (!this.organizationId) return;

    this.condominiumService
      .getCondominiumsByOrganization(this.organizationId, 0, 100)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.condominiums = response.data || [];
        },
        error: (error) => {
          console.error('Error al cargar conjuntos:', error);
        }
      });
  }

  loadMemberships(): void {
    if (!this.organizationId) return;

    this.membershipService
      .getMembershipsByOrganization(this.organizationId, 0, 100)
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

  editOrganization(): void {
    this.router.navigate(['/organizations', this.organizationId, 'edit']);
  }

  deleteOrganization(): void {
    if (!this.organizationId) return;

    if (confirm('¿Estás seguro de que deseas eliminar esta organización?')) {
      this.organizationService
        .deleteOrganization(this.organizationId)
        .pipe(takeUntil(this.destroy$))
        .subscribe({
          next: () => {
            this.snackBar.open('Organización eliminada', 'Cerrar', { duration: 3000 });
            this.router.navigate(['/organizations']);
          },
          error: (error) => {
            console.error('Error al eliminar organización:', error);
            this.snackBar.open('Error al eliminar la organización', 'Cerrar', { duration: 5000 });
          }
        });
    }
  }

  goBack(): void {
    this.router.navigate(['/organizations']);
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
