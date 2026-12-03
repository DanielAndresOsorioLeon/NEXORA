/**
 * Componente de Formulario Genérico Reutilizable
 * FASE 4 - Frontend Angular - Shared Components
 */

import { Component, Input, Output, EventEmitter, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ReactiveFormsModule, FormGroup, FormBuilder, Validators } from '@angular/forms';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSlideToggleModule } from '@angular/material/slide-toggle';

export interface FormFieldConfig {
  name: string;
  label: string;
  type: 'text' | 'email' | 'password' | 'number' | 'select' | 'toggle' | 'textarea';
  value?: any;
  placeholder?: string;
  required?: boolean;
  pattern?: string;
  minLength?: number;
  maxLength?: number;
  min?: number;
  max?: number;
  options?: { value: any; label: string }[];
  disabled?: boolean | null;
  helperText?: string;
  errorMessages?: { [key: string]: string };
}

@Component({
  selector: 'app-generic-form',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSlideToggleModule
  ],
  templateUrl: './generic-form.component.html',
  styleUrls: ['./generic-form.component.scss']
})
export class GenericFormComponent implements OnInit {
  @Input() fields: FormFieldConfig[] = [];
  @Input() isLoading = false;
  @Input() isSubmitting = false;
  @Input() submitButtonText = 'Enviar';
  @Input() cancelButtonText = 'Cancelar';
  @Input() title?: string;

  @Output() formSubmitted = new EventEmitter<any>();
  @Output() formCancelled = new EventEmitter<void>();

  form!: FormGroup;

  constructor(private formBuilder: FormBuilder) {}

  ngOnInit(): void {
    this.createForm();
  }

  private createForm(): void {
    const formConfig: { [key: string]: any } = {};

    this.fields.forEach(field => {
      const validators = [];

      if (field.required) validators.push(Validators.required);
      if (field.minLength) validators.push(Validators.minLength(field.minLength));
      if (field.maxLength) validators.push(Validators.maxLength(field.maxLength));
      if (field.type === 'email') validators.push(Validators.email);
      if (field.pattern) validators.push(Validators.pattern(field.pattern));
      if (field.min !== undefined) validators.push(Validators.min(field.min));
      if (field.max !== undefined) validators.push(Validators.max(field.max));

      formConfig[field.name] = [
        { value: field.value || '', disabled: field.disabled },
        validators
      ];
    });

    this.form = this.formBuilder.group(formConfig);
  }

  getFieldError(fieldName: string): string {
    const control = this.form.get(fieldName);
    const field = this.fields.find(f => f.name === fieldName);

    if (!control || !control.errors) return '';

    const errorKey = Object.keys(control.errors)[0];
    if (field?.errorMessages?.[errorKey]) {
      return field.errorMessages[errorKey];
    }

    const defaultMessages: { [key: string]: string } = {
      required: 'Este campo es obligatorio',
      email: 'Ingrese un email válido',
      minlength: `Mínimo ${control.errors['minlength']?.requiredLength} caracteres`,
      maxlength: `Máximo ${control.errors['maxlength']?.requiredLength} caracteres`,
      min: `Mínimo ${control.errors['min']?.min}`,
      max: `Máximo ${control.errors['max']?.max}`,
      pattern: 'Formato inválido'
    };

    return defaultMessages[errorKey] || 'Campo inválido';
  }

  hasError(fieldName: string): boolean {
    const control = this.form.get(fieldName);
    return !!(control && control.invalid && (control.dirty || control.touched));
  }

  onSubmit(): void {
    if (this.form.valid) {
      this.formSubmitted.emit(this.form.getRawValue());
    }
  }

  onCancel(): void {
    this.formCancelled.emit();
  }
}
