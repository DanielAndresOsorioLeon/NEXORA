/**
 * Componente de Formulario de Organizaciones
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

import { OrganizationService } from '../../../../shared/services/organization.service';
import { Organization } from '../../../../shared/models';

@Component({
  selector: 'app-organizations-form',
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
  templateUrl: './organizations-form.component.html',
  styleUrls: ['./organizations-form.component.scss']
})
export class OrganizationsFormComponent implements OnInit, OnDestroy {
  form!: FormGroup;
  isLoading = false;
  isSubmitting = false;
  isEditMode = false;
  organizationId: string | null = null;

  organizationTypes = [
    { value: 'COMPANY', label: 'Empresa' },
    { value: 'INDEPENDENT', label: 'Independiente' },
    { value: 'HOA', label: 'Asociación de Propietarios' }
  ];

  private destroy$ = new Subject<void>();

  constructor(
    private formBuilder: FormBuilder,
    private organizationService: OrganizationService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {
    this.createForm();
  }

  ngOnInit(): void {
    this.organizationId = this.activatedRoute.snapshot.paramMap.get('id');
    
    if (this.organizationId && this.organizationId !== 'new') {
      this.isEditMode = true;
      this.loadOrganization();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  createForm(): void {
    this.form = this.formBuilder.group({
      name: ['', [Validators.required, Validators.minLength(3)]],
      organization_type: ['COMPANY', Validators.required],
      address: ['', Validators.required],
      city: ['', Validators.required],
      state: ['', Validators.required],
      postal_code: ['', Validators.required],
      phone: ['', [Validators.required, Validators.pattern(/^[0-9\-\+\(\)]+$/)]],
      email: ['', [Validators.required, Validators.email]],
      is_active: [true]
    });
  }

  loadOrganization(): void {
    if (!this.organizationId) return;

    this.isLoading = true;
    this.organizationService
      .getOrganizationById(this.organizationId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.form.patchValue(response.data);
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar organización:', error);
          this.snackBar.open('Error al cargar la organización', 'Cerrar', { duration: 5000 });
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
      ? this.organizationService.updateOrganization(this.organizationId!, formValue)
      : this.organizationService.createOrganization(formValue);

    request$
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.snackBar.open(
            this.isEditMode ? 'Organización actualizada' : 'Organización creada',
            'Cerrar',
            { duration: 3000 }
          );
          this.router.navigate(['/organizations']);
        },
        error: (error) => {
          console.error('Error al guardar organización:', error);
          this.snackBar.open('Error al guardar la organización', 'Cerrar', { duration: 5000 });
          this.isSubmitting = false;
        }
      });
  }

  onCancel(): void {
    this.router.navigate(['/organizations']);
  }

  getFieldError(fieldName: string): string {
    const field = this.form.get(fieldName);
    if (field?.hasError('required')) {
      return `${this.getFieldLabel(fieldName)} es requerido`;
    }
    if (field?.hasError('minlength')) {
      return `${this.getFieldLabel(fieldName)} debe tener al menos 3 caracteres`;
    }
    if (field?.hasError('email')) {
      return 'Email inválido';
    }
    if (field?.hasError('pattern')) {
      return 'Formato no válido';
    }
    return '';
  }

  private getFieldLabel(fieldName: string): string {
    const labels: { [key: string]: string } = {
      name: 'Nombre',
      organization_type: 'Tipo de Organización',
      address: 'Dirección',
      city: 'Ciudad',
      state: 'Departamento',
      postal_code: 'Código Postal',
      phone: 'Teléfono',
      email: 'Email'
    };
    return labels[fieldName] || fieldName;
  }
}
