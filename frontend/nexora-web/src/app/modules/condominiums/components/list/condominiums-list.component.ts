/**
 * Componente de Lista de Conjuntos (Condominiums)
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

import { CondominiumService } from '../../../../shared/services/condominium.service';
import { Condominium } from '../../../../shared/models';

@Component({
  selector: 'app-condominiums-list',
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
  templateUrl: './condominiums-list.component.html',
  styleUrls: ['./condominiums-list.component.scss']
})
export class CondominiumsListComponent implements OnInit, OnDestroy {
  condominiums: Condominium[] = [];
  displayedColumns: string[] = ['name', 'address', 'type', 'totalUnits', 'status', 'actions'];
  
  isLoading = false;
  totalItems = 0;
  pageSize = 10;
  currentPage = 0;
  
  searchTerm = '';
  
  private destroy$ = new Subject<void>();

  constructor(
    private condominiumService: CondominiumService,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit(): void {
    this.loadCondominiums();
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  loadCondominiums(): void {
    this.isLoading = true;
    this.condominiumService
      .getCondominiums(this.currentPage * this.pageSize, this.pageSize)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.condominiums = response.data;
          this.totalItems = response.total;
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar conjuntos:', error);
          this.snackBar.open('Error al cargar los conjuntos', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  onPageChange(event: PageEvent): void {
    this.currentPage = event.pageIndex;
    this.pageSize = event.pageSize;
    this.loadCondominiums();
  }

  onSortChange(sort: Sort): void {
    console.log('Sort:', sort);
  }

  onSearch(): void {
    this.currentPage = 0;
    this.loadCondominiums();
  }

  viewCondominium(id: string): void {
    this.router.navigate(['/condominiums', id]);
  }

  editCondominium(id: string): void {
    this.router.navigate(['/condominiums', id, 'edit']);
  }

  deleteCondominium(id: string): void {
    if (confirm('¿Estás seguro de que deseas eliminar este conjunto?')) {
      this.condominiumService
        .deleteCondominium(id)
        .pipe(takeUntil(this.destroy$))
        .subscribe({
          next: () => {
            this.snackBar.open('Conjunto eliminado', 'Cerrar', { duration: 3000 });
            this.loadCondominiums();
          },
          error: (error) => {
            console.error('Error al eliminar conjunto:', error);
            this.snackBar.open('Error al eliminar el conjunto', 'Cerrar', { duration: 5000 });
          }
        });
    }
  }

  createCondominium(): void {
    this.router.navigate(['/condominiums/new']);
  }

  getStatusClass(status: boolean): string {
    return status ? 'status-active' : 'status-inactive';
  }

  getStatusText(status: boolean): string {
    return status ? 'Activo' : 'Inactivo';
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
}
