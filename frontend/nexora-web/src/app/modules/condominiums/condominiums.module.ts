/**
 * Módulo de Conjuntos (Condominiums)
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
import { CondominiumsListComponent } from './components/list/condominiums-list.component';
import { CondominiumsFormComponent } from './components/form/condominiums-form.component';
import { CondominiumsDetailComponent } from './components/detail/condominiums-detail.component';

const routes: Routes = [
  {
    path: '',
    component: CondominiumsListComponent
  },
  {
    path: 'new',
    component: CondominiumsFormComponent
  },
  {
    path: ':id',
    component: CondominiumsDetailComponent
  },
  {
    path: ':id/edit',
    component: CondominiumsFormComponent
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
    CondominiumsListComponent,
    CondominiumsFormComponent,
    CondominiumsDetailComponent
  ]
})
export class CondominiumsModule { }
