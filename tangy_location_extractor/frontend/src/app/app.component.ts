import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { HttpErrorResponse } from '@angular/common/http';
import { MatDialog, MatDialogModule } from '@angular/material/dialog';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatIconModule } from '@angular/material/icon';
import { MatSelectModule } from '@angular/material/select';
import { MatSnackBar, MatSnackBarModule } from '@angular/material/snack-bar';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatButtonModule } from '@angular/material/button';
import { TranslateModule, TranslateService } from '@ngx-translate/core';

import { ConsentModalComponent } from './components/consent-modal/consent-modal.component';
import { DataTableComponent } from './components/data-table/data-table.component';
import { UploadZoneComponent } from './components/upload-zone/upload-zone.component';
import { ExtractService } from './services/extract.service';
import { ExtractionResponse } from './models/extraction.models';

const CONSENT_KEY = 'tle_consent';

export type AppState = 'idle' | 'uploading' | 'results' | 'error';

@Component({
  standalone: true,
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrl: './app.component.scss',
  imports: [
    CommonModule,
    TranslateModule,
    MatToolbarModule,
    MatIconModule,
    MatFormFieldModule,
    MatSelectModule,
    MatDialogModule,
    MatSnackBarModule,
    MatButtonModule,
    ConsentModalComponent,
    UploadZoneComponent,
    DataTableComponent,
  ],
})
export class AppComponent implements OnInit {
  consentReady = false;
  state: AppState = 'idle';
  processing = false;
  extractionResult: ExtractionResponse | null = null;
  currentDir: 'rtl' | 'ltr' = 'ltr';
  currentLang = 'fr';

  constructor(
    private readonly translate: TranslateService,
    private readonly dialog: MatDialog,
    private readonly extractService: ExtractService,
    private readonly snackBar: MatSnackBar,
  ) {
    this.translate.addLangs(['fr', 'ar', 'en']);
    this.translate.setDefaultLang('fr');
  }

  ngOnInit(): void {
    this.applyLanguage(this.translate.getDefaultLang() ?? 'fr');
    this.translate.onLangChange.subscribe((e) => {
      this.applyLanguage(e.lang);
    });
    this.ensureConsent();
  }

  private applyLanguage(lang: string): void {
    this.currentLang = lang;
    this.translate.use(lang);
    document.documentElement.lang = lang;
    this.currentDir = lang === 'ar' ? 'rtl' : 'ltr';
    document.documentElement.dir = this.currentDir;
  }

  setLang(lang: string): void {
    this.applyLanguage(lang);
  }

  private ensureConsent(): void {
    const raw = sessionStorage.getItem(CONSENT_KEY);
    if (raw) {
      try {
        const parsed = JSON.parse(raw) as { consented?: boolean };
        if (parsed?.consented === true) {
          this.consentReady = true;
          return;
        }
      } catch {
        /* open dialog */
      }
    }

    this.dialog
      .open(ConsentModalComponent, {
        disableClose: true,
        width: 'min(540px, 92vw)',
        autoFocus: 'first-tabbable',
      })
      .afterClosed()
      .subscribe((accepted: boolean | undefined) => {
        if (accepted) {
          this.consentReady = true;
        }
      });
  }

  onFileSelected(payload: { file: File; languageHint: string }): void {
    this.processing = true;
    this.state = 'uploading';
    this.extractService.extractFromFile(payload.file, payload.languageHint).subscribe({
      next: (res) => {
        this.extractionResult = res;
        this.state = 'results';
        this.processing = false;
      },
      error: (err: HttpErrorResponse) => {
        let message = this.translate.instant('ERROR_EXTRACTION');
        if (err?.error?.detail && typeof err.error.detail === 'string') {
          message = err.error.detail;
        } else if (err?.status === 413) {
          message = this.translate.instant('ERROR_FILE_SIZE');
        } else if (err?.status === 422) {
          message = this.translate.instant('ERROR_FILE_TYPE');
        }
        this.snackBar.open(message, this.translate.instant('BTN_CLOSE') || '✕', {
          duration: 8000,
          panelClass: ['snack-error'],
        });
        this.state = 'error';
        this.processing = false;
      },
    });
  }

  onResetRequested(): void {
    this.state = 'idle';
    this.extractionResult = null;
  }
}
