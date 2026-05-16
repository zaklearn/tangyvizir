import { CommonModule } from '@angular/common';
import {
  Component,
  EventEmitter,
  HostBinding,
  Input,
  OnChanges,
  OnDestroy,
  OnInit,
  Output,
  SimpleChanges,
  ViewChild,
  inject,
} from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatIconModule } from '@angular/material/icon';
import { MatPaginator, MatPaginatorModule } from '@angular/material/paginator';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatSort, MatSortModule } from '@angular/material/sort';
import { MatTableDataSource, MatTableModule } from '@angular/material/table';
import { TranslateModule, TranslateService } from '@ngx-translate/core';
import { Subscription } from 'rxjs';

import { StudentRecord, ExtractionResponse } from '../../models/extraction.models';

// Re-export for backward compatibility
export { StudentRecord, ExtractionResponse };

const CSV_KEYS: (keyof StudentRecord)[] = [
  'region',
  'academie',
  'delegation',
  'ville',
  'niveau',
  'nom',
  'prenom',
];

@Component({
  standalone: true,
  selector: 'app-data-table',
  templateUrl: './data-table.component.html',
  styleUrl: './data-table.component.scss',
  imports: [
    CommonModule,
    MatTableModule,
    MatPaginatorModule,
    MatSortModule,
    MatButtonModule,
    MatCardModule,
    MatSnackBarModule,
    MatIconModule,
    TranslateModule,
  ],
})
export class DataTableComponent implements OnInit, OnDestroy, OnChanges {
  private readonly snackBar = inject(MatSnackBar);
  private readonly translate = inject(TranslateService);
  private langSub?: Subscription;

  @Input() extractionResult: ExtractionResponse | null = null;

  @Output() readonly resetRequested = new EventEmitter<void>();

  @ViewChild(MatPaginator) set matPaginator(paginator: MatPaginator | undefined) {
    this.dataSource.paginator = paginator ?? null;
  }

  @ViewChild(MatSort) set matSort(sort: MatSort | undefined) {
    this.dataSource.sort = sort ?? null;
  }

  @HostBinding('attr.dir') layoutDir: 'rtl' | 'ltr' = 'ltr';

  readonly displayedColumns: (keyof StudentRecord)[] = [...CSV_KEYS];
  readonly dataSource = new MatTableDataSource<StudentRecord>([]);

  ngOnInit(): void {
    this.applyDir();
    this.langSub = this.translate.onLangChange.subscribe(() => this.applyDir());
  }

  ngOnDestroy(): void {
    this.langSub?.unsubscribe();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['extractionResult']) {
      const records = this.extractionResult?.records ?? [];
      this.dataSource.data = [...records];
      queueMicrotask(() => {
        this.dataSource.paginator?.firstPage();
      });
    }
  }

  private applyDir(): void {
    this.layoutDir = this.translate.currentLang === 'ar' ? 'rtl' : 'ltr';
  }

  cellUnreadable(row: StudentRecord, key: keyof StudentRecord): boolean {
    return row[key] === '[UNREADABLE]';
  }

  displayValue(value: string | null): string {
    return value ?? '';
  }

  exportCsv(): void {
    const records = this.extractionResult?.records ?? [];
    const escape = (raw: string | null): string => {
      const s = raw ?? '';
      if (/[",\r\n]/.test(s)) {
        return `"${s.replace(/"/g, '""')}"`;
      }
      return s;
    };
    const headerLine = CSV_KEYS.join(',');
    const body = records
      .map((r) => CSV_KEYS.map((k) => escape(r[k])).join(','))
      .join('\r\n');
    const bom = '\uFEFF';
    const csv = `${bom}${headerLine}\r\n${body}`;
    const today = new Date();
    const y = today.getFullYear();
    const m = String(today.getMonth() + 1).padStart(2, '0');
    const d = String(today.getDate()).padStart(2, '0');
    const filename = `location-list-export-${y}-${m}-${d}.csv`;
    const blob = new Blob([csv], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  async copyTsv(): Promise<void> {
    const records = this.extractionResult?.records ?? [];
    const lines = [
      CSV_KEYS.join('\t'),
      ...records.map((r) =>
        CSV_KEYS.map((k) => (r[k] ?? '').replace(/\t/g, ' ')).join('\t'),
      ),
    ];
    const text = lines.join('\n');
    try {
      await navigator.clipboard.writeText(text);
      this.snackBar.open(this.translate.instant('COPIED_SUCCESS'), '', {
        duration: 2000,
      });
    } catch {
      this.snackBar.open(
        this.translate.instant('ERROR_EXTRACTION'),
        '',
        { duration: 3000 },
      );
    }
  }

  reset(): void {
    this.resetRequested.emit();
  }
}
