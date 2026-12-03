/**
 * Componente de Formulario de Membresías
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

import { MembershipService } from '../../../../shared/services/membership.service';
import { CondominiumService } from '../../../../shared/services/condominium.service';
import { Condominium } from '../../../../shared/models';

@Component({
  selector: 'app-memberships-form',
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
  templateUrl: './memberships-form.component.html',
  styleUrls: ['./memberships-form.component.scss']
})
export class MembershipsFormComponent implements OnInit, OnDestroy {
  form!: FormGroup;
  isLoading = false;
  isSubmitting = false;
  isEditMode = false;
  membershipId: string | null = null;
  condominiums: Condominium[] = [];

  roles = [
    { value: 'ADMIN', label: 'Administrador' },
    { value: 'RESIDENT', label: 'Residente' },
    { value: 'STAFF', label: 'Personal' },
    { value: 'OWNER', label: 'Propietario' }
  ];

  private destroy$ = new Subject<void>();

  constructor(
    private formBuilder: FormBuilder,
    private membershipService: MembershipService,
    private condominiumService: CondominiumService,
    private activatedRoute: ActivatedRoute,
    private router: Router,
    private snackBar: MatSnackBar
  ) {
    this.createForm();
  }

  ngOnInit(): void {
    this.loadCondominiums();
    this.membershipId = this.activatedRoute.snapshot.paramMap.get('id');
    
    if (this.membershipId && this.membershipId !== 'new') {
      this.isEditMode = true;
      this.loadMembership();
    }
  }

  ngOnDestroy(): void {
    this.destroy$.next();
    this.destroy$.complete();
  }

  createForm(): void {
    this.form = this.formBuilder.group({
      name: ['', [Validators.required, Validators.minLength(3)]],
      email: ['', [Validators.required, Validators.email]],
      phone: ['', [Validators.required, Validators.pattern(/^[0-9\-\+\(\)]+$/)]],
      role: ['RESIDENT', Validators.required],
      condominium_id: ['', Validators.required],
      is_active: [true]
    });
  }

  loadCondominiums(): void {
    this.condominiumService
      .getCondominiums(0, 1000)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.condominiums = response.data;
        },
        error: (error) => {
          console.error('Error al cargar conjuntos:', error);
          this.snackBar.open('Error al cargar conjuntos', 'Cerrar', { duration: 5000 });
        }
      });
  }

  loadMembership(): void {
    if (!this.membershipId) return;

    this.isLoading = true;
    this.membershipService
      .getMembershipById(this.membershipId)
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: (response) => {
          this.form.patchValue(response.data);
          this.isLoading = false;
        },
        error: (error) => {
          console.error('Error al cargar membresía:', error);
          this.snackBar.open('Error al cargar la membresía', 'Cerrar', { duration: 5000 });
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
      ? this.membershipService.updateMembership(this.membershipId!, formValue)
      : this.membershipService.createMembership(formValue);

    request$
      .pipe(takeUntil(this.destroy$))
      .subscribe({
        next: () => {
          this.snackBar.open(
            this.isEditMode ? 'Membresía actualizada' : 'Membresía creada',
            'Cerrar',
            { duration: 3000 }
          );
          this.router.navigate(['/memberships']);
        },
        error: (error) => {
          console.error('Error al guardar membresía:', error);
          this.snackBar.open('Error al guardar la membresía', 'Cerrar', { duration: 5000 });
          this.isSubmitting = false;
        }
      });
  }

  onCancel(): void {
    this.router.navigate(['/memberships']);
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
      return 'Formato de teléfono no válido';
    }
    return '';
  }

  private getFieldLabel(fieldName: string): string {
    const labels: { [key: string]: string } = {
      name: 'Nombre',
      email: 'Email',
      phone: 'Teléfono',
      role: 'Rol',
      condominium_id: 'Conjunto'
    };
    return labels[fieldName] || fieldName;
  }
}
