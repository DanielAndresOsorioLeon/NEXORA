/**
 * Módulo de Membresías
 * FASE 4 - Frontend Angular
 */

import { NgModule } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormsModule } from '@angular/forms';
import { RouterModule, Routes } from '@angular/router';

// Material Imports
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule } from '@angular/material/paginator';
import { MatSortModule } from '@angular/material/sort';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatInputModule } from '@angular/material/input';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatSelectModule } from '@angular/material/select';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { MatSnackBarModule } from '@angular/material/snack-bar';
import { MatCardModule } from '@angular/material/card';
import { MatDividerModule } from '@angular/material/divider';
import { MatTabsModule } from '@angular/material/tabs';
import { MatTooltipModule } from '@angular/material/tooltip';

// Components
import { MembershipsListComponent } from './components/list/memberships-list.component';
import { MembershipsFormComponent } from './components/form/memberships-form.component';
import { MembershipsDetailComponent } from './components/detail/memberships-detail.component';

const routes: Routes = [
  {
    path: '',
    component: MembershipsListComponent
  },
  {
    path: 'new',
    component: MembershipsFormComponent
  },
  {
    path: ':id',
    component: MembershipsDetailComponent
  },
  {
    path: ':id/edit',
    component: MembershipsFormComponent
  }
];

@NgModule({
  declarations: [],
  imports: [
    CommonModule,
    ReactiveFormsModule,
    FormsModule,
    RouterModule.forChild(routes),
    
    // Material
    MatTableModule,
    MatPaginatorModule,
    MatSortModule,
    MatButtonModule,
    MatIconModule,
    MatInputModule,
    MatFormFieldModule,
    MatSelectModule,
    MatProgressSpinnerModule,
    MatSlideToggleModule,
    MatSnackBarModule,
    MatCardModule,
    MatDividerModule,
    MatTabsModule,
    MatTooltipModule,
    
    // Standalone Components
    MembershipsListComponent,
    MembershipsFormComponent,
    MembershipsDetailComponent
  ]
})
export class MembershipsModule { }
