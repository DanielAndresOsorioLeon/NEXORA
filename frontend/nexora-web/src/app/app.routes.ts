import { Routes } from '@angular/router';

export const routes: Routes = [
  {
    path: 'organizations',
    loadChildren: () => import('./modules/organizations/organizations.module').then(m => m.OrganizationsModule)
  },
  {
    path: 'condominiums',
    loadChildren: () => import('./modules/condominiums/condominiums.module').then(m => m.CondominiumsModule)
  },
  {
    path: 'memberships',
    loadChildren: () => import('./modules/memberships/memberships.module').then(m => m.MembershipsModule)
  },
  {
    path: 'audit',
    loadChildren: () => import('./modules/audit/audit.module').then(m => m.AuditModule)
  },
  {
    path: '',
    redirectTo: 'organizations',
    pathMatch: 'full'
  }
];
