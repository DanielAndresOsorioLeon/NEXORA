/**
 * Componente de Toast Reutilizable
 * FASE 4 - Frontend Angular - Shared Components
 */

import { Component, Inject } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatSnackBarModule, MAT_SNACK_BAR_DATA } from '@angular/material/snack-bar';
import { MatIconModule } from '@angular/material/icon';

export interface ToastData {
  message: string;
  type?: 'success' | 'error' | 'warning' | 'info';
  duration?: number;
}

@Component({
  selector: 'app-toast',
  standalone: true,
  imports: [
    CommonModule,
    MatSnackBarModule,
    MatIconModule
  ],
  templateUrl: './toast.component.html',
  styleUrls: ['./toast.component.scss']
})
export class ToastComponent {
  constructor(@Inject(MAT_SNACK_BAR_DATA) public data: ToastData) {
    if (!this.data.type) this.data.type = 'info';
    if (!this.data.duration) this.data.duration = 3000;
  }

  getIconClass(): string {
    return `toast-${this.data.type}`;
  }

  getIcon(): string {
    switch (this.data.type) {
      case 'success':
        return 'check_circle';
      case 'error':
        return 'error';
      case 'warning':
        return 'warning';
      default:
        return 'info';
    }
  }
}
