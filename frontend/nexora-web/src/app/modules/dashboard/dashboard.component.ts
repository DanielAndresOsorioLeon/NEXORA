/**
 * Componente Dashboard
 * FASE 4 - Frontend Angular
 */

import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AuthService, OrganizationService, CondominiumService } from '../../shared/services';
import { User, Organization, Condominium, UserRole } from '../../shared/models';
import { Observable, forkJoin } from 'rxjs';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './dashboard.component.html',
  styleUrls: ['./dashboard.component.scss']
})
export class DashboardComponent implements OnInit {
  currentUser: User | null = null;
  organizations: Organization[] = [];
  condominiums: Condominium[] = [];
  loading = false;
  UserRole = UserRole;

  stats = {
    organizationsCount: 0,
    condominiumsCount: 0,
    activeMemberships: 0
  };

  constructor(
    private authService: AuthService,
    private organizationService: OrganizationService,
    private condominiumService: CondominiumService
  ) {}

  ngOnInit(): void {
    this.loadDashboardData();
  }

  private loadDashboardData(): void {
    this.loading = true;
    this.currentUser = this.authService.getCurrentUser();

    if (!this.currentUser) {
      this.loading = false;
      return;
    }

    // Cargar organizaciones y conjuntos
    const requests = [];

    if (this.currentUser.role === UserRole.SUPER_ADMIN || this.currentUser.role === UserRole.COMPANY_ADMIN) {
      requests.push(
        this.organizationService.getOrganizations(0, 100)
      );
    }

    if (this.currentUser.organizations && this.currentUser.organizations.length > 0) {
      requests.push(
        this.condominiumService.getCondominiums(this.currentUser.organizations[0], 0, 100)
      );
    }

    if (requests.length > 0) {
      forkJoin(requests).subscribe({
        next: (responses: any) => {
          if (responses[0]) {
            this.organizations = responses[0].data;
            this.stats.organizationsCount = responses[0].pagination.total;
          }
          if (responses[1]) {
            this.condominiums = responses[1].data;
            this.stats.condominiumsCount = responses[1].pagination.total;
          }
          this.loading = false;
        },
        error: (error) => {
          console.error('Error loading dashboard:', error);
          this.loading = false;
        }
      });
    } else {
      this.loading = false;
    }
  }
}
