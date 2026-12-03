/**
 * Componente de Tabla Genérica Reutilizable
 * FASE 4 - Frontend Angular - Shared Components
 */

import { Component, Input, Output, EventEmitter, OnInit, OnChanges } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatTableModule } from '@angular/material/table';
import { MatPaginatorModule, PageEvent } from '@angular/material/paginator';
import { MatSortModule, Sort } from '@angular/material/sort';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatTooltipModule } from '@angular/material/tooltip';

export interface TableAction {
  icon: string;
  tooltip: string;
  color?: string;
  callback: (row: any) => void;
}

export interface TableColumn {
  key: string;
  label: string;
  sortable?: boolean;
  width?: string;
  formatValue?: (value: any) => string;
}

@Component({
  selector: 'app-generic-table',
  standalone: true,
  imports: [
    CommonModule,
    MatTableModule,
    MatPaginatorModule,
    MatSortModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatTooltipModule
  ],
  templateUrl: './generic-table.component.html',
  styleUrls: ['./generic-table.component.scss']
})
export class GenericTableComponent implements OnInit, OnChanges {
  @Input() dataSource: any[] = [];
  @Input() columns: TableColumn[] = [];
  @Input() actions: TableAction[] = [];
  @Input() isLoading = false;
  @Input() totalItems = 0;
  @Input() pageSize = 10;
  @Input() currentPage = 0;
  @Input() pageSizeOptions: number[] = [5, 10, 25, 50];
  @Input() showPaginator = true;

  @Output() pageChanged = new EventEmitter<PageEvent>();
  @Output() sortChanged = new EventEmitter<Sort>();

  displayedColumns: string[] = [];

  ngOnInit(): void {
    this.updateDisplayedColumns();
  }

  ngOnChanges(): void {
    this.updateDisplayedColumns();
  }

  private updateDisplayedColumns(): void {
    this.displayedColumns = [
      ...this.columns.map(col => col.key),
      ...(this.actions.length > 0 ? ['actions'] : [])
    ];
  }

  getColumnLabel(key: string): string {
    const column = this.columns.find(col => col.key === key);
    return column?.label || key;
  }

  formatCellValue(row: any, column: TableColumn): string {
    const value = row[column.key];
    return column.formatValue ? column.formatValue(value) : value;
  }

  onPageChange(event: PageEvent): void {
    this.pageChanged.emit(event);
  }

  onSortChange(sort: Sort): void {
    this.sortChanged.emit(sort);
  }

  executeAction(action: TableAction, row: any): void {
    action.callback(row);
  }
}
