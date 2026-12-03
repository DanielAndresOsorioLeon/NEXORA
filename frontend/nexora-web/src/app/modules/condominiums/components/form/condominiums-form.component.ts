/**
 * Componente de Formulario de Conjuntos
 * FASE 4 - Frontend Angular
 */

import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormBuilder, FormGroup, Validators } from '@angular/forms';
import { RouterModule, ActivatedRoute, Router } from '@angular/router';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { Subject } from 'rxjs';
import { takeUntil } from 'rxjs/operators';

import { CondominiumService } from '../../../../shared/services/condominium.service';
import { Condominium } from '../../../../shared/models';

@Component({
  selector: 'app-condominiums-form',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    RouterModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSlideToggleModule,
    MatSnackBarModule
  ],
  templateUrl: './condominiums-form.component.html',
  styleUrls: ['./condominiums-form.component.scss']
})
export class CondominiumsFormComponent implements OnInit, OnDestroy {
  form!: FormGroup;
  isLoading = false;
  isSubmitting = false;
  isEditMode = false;
  condominiumId: string | null = null;

  condominiumTypes = [
    { value: 'APARTMENT_BUILDING', label: 'Edificio de Apartamentos' },
    { value: 'TOWNHOUSE_COMPLEX', label: 'Complejo de Townhouses' },
    { value: 'GATED_COMMUNITY', label: 'Comunidad Cerrada' },
    { value: 'COMMERCIAL', label: 'Comercial' },
    { value: 'MIXED_USE', label: 'Uso Mixto' }
  ];

  private destroy$ = new Subject<void>();

  constructor(
    private formBuilder: FormBuilder,
    private condominiumService: CondominiumService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {
    this.createForm();
  }

  ngOnInit(): void {
    this.condominiumId = this.activatedRoute.snapshot.paramMap.get('id');
    
    if (this.condominiumId && this.condominiumId !== 'new') {
      this.isEditMode = true;
      this.loadCondominium();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  createForm(): void {
    this.form = this.formBuilder.group({
      name: ['', [Validators.required, Validators.minLength(3)]],
      address: ['', Validators.required],
      city: ['', Validators.required],
      state: ['', Validators.required],
      postal_code: ['', Validators.required],
      total_units: ['', [Validators.required, Validators.min(1)]],
      condominium_type: ['APARTMENT_BUILDING', Validators.required],
      is_active: [true]
    });
  }

  loadCondominium(): void {
    if (!this.condominiumId) return;

    this.isLoading = true;
    this.condominiumService
      .getCondominiumById(this.condominiumId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.form.patchValue(response.data);
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar conjunto:', error);
          this.snackBar.open('Error al cargar el conjunto', 'Cerrar', { duration: 5000 });
          this.isLoading = false;
        }
      });
  }

  onSubmit(): void {
    if (this.form.invalid) {
      this.snackBar.open('Por favor completa todos los campos requeridos', 'Cerrar', { duration: 5000 });
      return;
    }

    this.isSubmitting = true;
    const formValue = this.form.value;

    const request$ = this.isEditMode
      ? this.condominiumService.updateCondominium(this.condominiumId!, formValue)
      : this.condominiumService.createCondominium(formValue);

    request$
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: () => {
          this.snackBar.open(
            this.isEditMode ? 'Conjunto actualizado' : 'Conjunto creado',
            'Cerrar',
            { duration: 3000 }
          );
          this.router.navigate(['/condominiums']);
        },
        error: (error) => {
          console.error('Error al guardar conjunto:', error);
          this.snackBar.open('Error al guardar el conjunto', 'Cerrar', { duration: 5000 });
          this.isSubmitting = false;
        }
      });
  }

  onCancel(): void {
    this.router.navigate(['/condominiums']);
  }

  getFieldError(fieldName: string): string {
    const field = this.form.get(fieldName);
    if (field?.hasError('required')) {
      return `${this.getFieldLabel(fieldName)} es requerido`;
    }
    if (field?.hasError('minlength')) {
      return `${this.getFieldLabel(fieldName)} debe tener al menos 3 caracteres`;
    }
    if (field?.hasError('min')) {
      return `${this.getFieldLabel(fieldName)} debe ser mayor a 0`;
    }
    return '';
  }

  private getFieldLabel(fieldName: string): string {
    const labels: { [key: string]: string } = {
      name: 'Nombre',
      address: 'Dirección',
      city: 'Ciudad',
      state: 'Departamento',
      postal_code: 'Código Postal',
      total_units: 'Número de Unidades',
      condominium_type: 'Tipo de Conjunto'
    };
    return labels[fieldName] || fieldName;
  }
}
