/**
 * App Routing Module
 * FASE 4 - Frontend Angular
 */

import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { AuthGuard, RoleGuard } from './shared/guards';
import { LayoutComponent } from './shared/components/layout/layout.component';
import { DashboardComponent } from './modules/dashboard/dashboard.component';
import { UserRole } from './shared/models';

const routes: Routes = [
  {
    path: 'auth',
    loadChildren: () => import('./modules/auth/auth.module').then(m => m.AuthModule)
  },
  {
    path: 'dashboard',
    component: LayoutComponent,
    canActivate: [AuthGuard],
    children: [
      {
        path: '',
        component: DashboardComponent
      }
    ]
  },
  {
    path: 'organizations',
    component: LayoutComponent,
    canActivate: [AuthGuard, RoleGuard],
    canActivateChild: [RoleGuard],
    data: { roles: [UserRole.SUPER_ADMIN, UserRole.COMPANY_ADMIN] },
    children: [
      {
        path: '',
        loadChildren: () => import('./modules/organizations/organizations.module').then(m => m.OrganizationsModule)
      }
    ]
  },
  {
    path: 'condominiums',
    component: LayoutComponent,
    canActivate: [AuthGuard],
    children: [
      {
        path: '',
        loadChildren: () => import('./modules/condominiums/condominiums.module').then(m => m.CondominiumsModule)
      }
    ]
  },
  {
    path: 'memberships',
    component: LayoutComponent,
    canActivate: [AuthGuard],
    children: [
      {
        path: '',
        loadChildren: () => import('./modules/memberships/memberships.module').then(m => m.MembershipsModule)
      }
    ]
  },
  {
    path: 'audit',
    component: LayoutComponent,
    canActivate: [AuthGuard, RoleGuard],
    canActivateChild: [RoleGuard],
    data: { roles: [UserRole.SUPER_ADMIN, UserRole.COMPANY_ADMIN] },
    children: [
      {
        path: '',
        loadChildren: () => import('./modules/audit/audit.module').then(m => m.AuditModule)
      }
    ]
  },
  {
    path: '',
    redirectTo: '/dashboard',
    pathMatch: 'full'
  }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }
